package org.motiquies.retry;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.*;
import java.time.Instant;
import java.util.*;
import static java.nio.file.StandardOpenOption.*;
import static java.nio.file.LinkOption.NOFOLLOW_LINKS;
import static java.nio.file.StandardCopyOption.ATOMIC_MOVE;
import static org.motiquies.retry.Evidence.*;

/** The bootstrap owns all payloads and receipts. This class only arms or retires a pause. */
final class RetryGate {
    private static final String PROOF = "retry-paused.txt";
    private static final List<String> RECEIPTS = List.of("current","pending","committed","healthy","hold",
                                                        "failure.txt",PROOF,"journal.tsv");
    private final Path root, dir;
    private final Instant boot;
    record Status(Fault fault, String current, String token, String blocked) {
        boolean canRetry() { return blocked.isEmpty(); }
    }
    static final class Refused extends IOException {
        final String reason;
        Refused(String code) { super(code); reason=code; }
    }
    private interface Locked<T> { T call() throws IOException; }
    RetryGate(Path root, Instant boot) throws IOException {
        this.root=root.toRealPath();
        this.dir=this.root.resolve(".motiquies-update");
        this.boot=boot;
    }
    private static void check(boolean value,String error) throws Refused {
        if (!value) throw new Refused(error);
    }
    private boolean exists(String name) throws IOException {
        Path file=dir.resolve(name);
        if (Files.notExists(file,NOFOLLOW_LINKS)) return false;
        check(Files.isRegularFile(file,NOFOLLOW_LINKS),"METADATA");
        return true;
    }
    private <T> T locked(Locked<T> work) throws IOException {
        check(Files.isDirectory(dir,NOFOLLOW_LINKS),"DIRECTORY");
        exists("lock");
        try (var file=FileChannel.open(dir.resolve("lock"), CREATE, WRITE, NOFOLLOW_LINKS);
             var lock=file.tryLock()) {
            check(lock!=null,"BUSY");
            return work.call();
        } catch (OverlappingFileLockException e) { throw new Refused("BUSY"); }
    }

    /** No state directory is created by the add-on. No UI is triggered by an empty hold alone. */
    Status observe(Fault bridgeError) throws IOException {
        if (!Files.isDirectory(dir,NOFOLLOW_LINKS)) return null;
        return locked(() -> inspect(true,bridgeError));
    }

    private Status inspect(boolean canPause, Fault bridgeError) throws IOException {
        boolean held=exists("hold");
        boolean pending=exists("pending"), committed=exists("committed"), healthy=exists("healthy");
        String current=versionAt(dir.resolve("current"));
        String next=versionAt(dir.resolve("pending"));
        String ack=versionAt(dir.resolve("healthy"));
        boolean waiting=pending && committed && next.equals(ack) && !UNKNOWN.equals(next);
        String source=waiting?next:current;
        Fault nativeError=parse(text(dir.resolve("failure.txt"),511),false);
        Fault proof=held?parse(text(dir.resolve(PROOF),511),true):null;
        Timeline timeline=timeline(dir,current,boot);
        // A failure during confirmation or recovery must never be confused with an ordinary
        // pending install. A confirmed bridge can still fail its second-hop download.
        boolean bridgeReceipt=proof!=null && source.equals(BRIDGE) && source.equals(proof.source())
                && RELEASE.equals(proof.target()) && BRIDGE.equals(timeline.confirmed);
        if (nativeError!=null && (timeline.newerSuccess(nativeError) && !(bridgeReceipt && nativeError.equals(proof))
                || !nativeError.source().equals(source) && !(nativeError.stage().equals("RECOVERY")
                && nativeError.source().equals(UNKNOWN)))) nativeError=null;
        if (pending && (!waiting || !BRIDGE.equals(next))) {
            if (nativeError!=null && nativeError.stage().equals("RECOVERY"))
                return new Status(nativeError,current,"","RECOVERY");
            return null;
        }
        Fault fault=null;
        if (proof!=null && source.equals(proof.source()) && !timeline.newerSuccess(proof)) fault=proof;
        // The bootstrap may confirm the first hop after a protected prefetch failure.
        // Matching that bridge is not a success for the second hop.
        if (bridgeReceipt) fault=proof;
        if (fault==null && held && timeline.restored!=null && exists("journal.tsv")) {
            String target=nativeError!=null && nativeError.rollback() ? nativeError.target() : timeline.appliedTarget;
            // Only a display hint. The next signed plan is always checked again by the bootstrap.
            if (UNKNOWN.equals(target) && Set.of("3.4.3","3.4.4").contains(source)
                    && text(dir.resolve("journal.tsv"),MAX_JOURNAL).lines().anyMatch(line ->
                        line.startsWith("mods/motiquies-menus-0.2.11.jar\t")
                        && line.endsWith("\t183c5416dbd52eeb0e300bb151f1219873e2d7101b1f4ef6222b6ba280fb03f4")))
                target=BRIDGE;
            fault=new Fault(timeline.restored,"ROLLBACK","NO_CONFIRMATION",source,target);
        }
        if (fault==null && nativeError!=null) fault=nativeError;
        if (fault==null && !pending && !held && !BRIDGE.equals(current)) fault=timeline.legacy;
        if (fault==null && bridgeError!=null && BRIDGE.equals(source) && !held && !bridgeError.time().isBefore(boot)
                && stage(bridgeError.stage()) && validCode(bridgeError.code())
                && BRIDGE.equals(bridgeError.source()) && RELEASE.equals(bridgeError.target())
                && !Set.of("HOLD","BUSY","RECEIPT","ROLLBACK").contains(bridgeError.code())) fault=bridgeError;
        if (fault==null) return null;
        if (source.equals(UNKNOWN) || fault.stage().equals("RECOVERY") || fault.code().equals("RECOVERY"))
            return new Status(fault,source,"","RECOVERY");
        if (held && Files.size(dir.resolve("hold"))!=0) return new Status(fault,source,"","PROTECTED");
        if (committed && (fault.rollback() || !source.equals(ack))) return new Status(fault,source,"","RECEIPT");
        if (!committed && healthy && !fault.rollback()) return new Status(fault,source,"","RECEIPT");
        if (held && proof==null && !fault.rollback())
            return new Status(fault,source,"","PROTECTED");
        if (canPause && !held) {
            // Protect the next boot even if the player closes this screen without answering.
            check(!exists(PROOF) || parse(text(dir.resolve(PROOF),511),true)!=null,"METADATA");
            writeProof(fault);
            try (var flag=FileChannel.open(dir.resolve("hold"),CREATE_NEW,WRITE,NOFOLLOW_LINKS)) {
                flag.force(true);
            }
            held=true;
        }
        if (!held) return null;
        if (fault.rollback() && !exists("journal.tsv")) return new Status(fault,source,"","JOURNAL");
        if (exists("failure.txt") && nativeError==null && !fault.rollback())
            return new Status(fault,source,"","METADATA");
        return new Status(fault,source,stamp(),"");
    }

    private void writeProof(Fault fault) throws IOException {
        Path tmp=Files.createTempFile(dir,".retry-",".tmp");
        try {
            try (var f=FileChannel.open(tmp,WRITE,NOFOLLOW_LINKS)) {
                ByteBuffer buf=StandardCharsets.US_ASCII.encode(fault.wire()+"\n");
                while (buf.hasRemaining()) f.write(buf);
                f.force(true);
            }
            Files.move(tmp,dir.resolve(PROOF),ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
        } finally { Files.deleteIfExists(tmp); }
    }
    private static MessageDigest sha() {
        try { return MessageDigest.getInstance("SHA-256"); }
        catch (NoSuchAlgorithmException impossible) { throw new AssertionError(impossible); }
    }
    private String stamp() throws IOException {
        var digest=sha();
        for (String name:RECEIPTS) {
            digest.update(name.getBytes(StandardCharsets.US_ASCII));
            if (!exists(name)) { digest.update((byte)0); continue; }
            digest.update((byte)1);
            Path path=dir.resolve(name);
            var attrs=Files.readAttributes(path,BasicFileAttributes.class,NOFOLLOW_LINKS);
            digest.update((attrs.creationTime()+"|"+attrs.lastModifiedTime()+"|"+attrs.size()+"|").getBytes(StandardCharsets.US_ASCII));
            digest.update(bytes(path,name.equals("journal.tsv")?MAX_JOURNAL:512));
        }
        return HexFormat.of().formatHex(digest.digest());
    }

    private static Path checked(Path base, String path) throws IOException {
        check(path.length()<=300 && path.matches("(?:mods|kubejs|licenses)/(?:[a-zA-Z0-9_+.-]+/)*[a-zA-Z0-9_+.-]+")
                && !path.contains("..") && !path.contains("/./") && !path.endsWith(".")
                && !path.equalsIgnoreCase("mods/motiquies-updater.jar"),"JOURNAL");
        Path f=base;
        for (String part:path.split("/")) {
            check(!part.endsWith("."),"JOURNAL");
            f=f.resolve(part);
            check(!Files.isSymbolicLink(f),"LINK");
        }
        check(f.normalize().startsWith(base),"JOURNAL");
        return f;
    }
    private static String digest(Path f) throws IOException {
        if (Files.notExists(f,NOFOLLOW_LINKS)) return "-";
        check(Files.isRegularFile(f,NOFOLLOW_LINKS) && Files.size(f)<=67108864L,"CHANGED");
        var md=sha();
        try (var in=Files.newInputStream(f,READ,NOFOLLOW_LINKS)) {
            byte[] buf=new byte[65536]; long count=0;
            for (int n;(n=in.read(buf))>=0;) {
                count+=n;
                check(count<=67108864L,"CHANGED");
                md.update(buf,0,n);
            }
        }
        return HexFormat.of().formatHex(md.digest());
    }
    private static final String HELPER = "mods/motiquies-update-recovery-1.0.0.jar";

    private void verifyRestored(Status now) throws IOException {
        var journal=text(dir.resolve("journal.tsv"),MAX_JOURNAL);
        var rows=journal.split("\\R");
        check(!journal.isBlank() && rows.length<=128,"JOURNAL");
        Set<String> paths=new HashSet<>();
        long total=0;
        for (String line:rows) {
            String[] v=line.split("\t",-1);
            check(v.length==3 && paths.add(v[0].toLowerCase(Locale.ROOT)) && !v[1].equals(v[2])
                && v[1].matches("-|[a-f0-9]{64}") && v[2].matches("-|[a-f0-9]{64}"),"JOURNAL");
            Path live=checked(root,v[0]), backup=checked(dir.resolve("backup"),v[0]);
            check(Files.notExists(backup,NOFOLLOW_LINKS),"BACKUP");
            if (!v[1].equals("-")) {
                check(Files.isRegularFile(live,NOFOLLOW_LINKS),"CHANGED");
                total+=Files.size(live);
                check(total<=268435456,"CHANGED");
            }
            String actual = digest(live);
            if (actual.equals(v[1])) continue;
            // After the first 3.5.0 -> 3.5.1 rollback, this very add-on is absent.
            // A player may install the published helper to request a retry. Accept ONLY
            // that single newly added path with identical journal, stage and live hashes.
            // Neither promote stage nor modify a live file. Boot re-verifies the signed plan.
            check(RELEASE.equals(now.current()) && PATCH.equals(now.fault().target())
                && HELPER.equals(v[0]) && "-".equals(v[1]) && actual.equals(v[2])
                && actual.equals(digest(checked(dir.resolve("stage"), HELPER))), "CHANGED");
        }
    }
    /** Validate a fresh snapshot under the real bootstrap lock. Retire hold LAST.
     * A staged payload is never copied into the live game and must pass bootstrap validation again. */
    void retry(Status shown) throws IOException {
        check(shown!=null && shown.canRetry(),"PROTECTED");
        locked(() -> {
            check(Evidence.enabled(root),"DISABLED");
            Status now=inspect(false,null);
            check(shown.equals(now),"CHANGED");
            check(exists("hold") && Files.size(dir.resolve("hold"))==0,"PROTECTED");
            check(Files.isDirectory(root.resolve("mods"),NOFOLLOW_LINKS)
                && Files.isRegularFile(root.resolve("mods/motiquies-updater.jar"),NOFOLLOW_LINKS),"UPDATER");
            for (String folder:List.of("stage","backup")) {
                Path path=dir.resolve(folder);
                check(Files.notExists(path,NOFOLLOW_LINKS) || Files.isDirectory(path,NOFOLLOW_LINKS),"LINK");
            }
            if (now.fault().rollback()) verifyRestored(now);
            check(stamp().equals(shown.token()) && Evidence.enabled(root),"CHANGED");
            Path history=Files.createTempDirectory(dir,"retry-history-");
            List<String> moved=new ArrayList<>();
            try {
                // Only a completed rollback can leave an obsolete healthy receipt.
                if (now.fault().rollback() && !exists("pending") && !exists("committed") && exists("healthy")) {
                    check(!versionAt(dir.resolve("healthy")).equals(UNKNOWN),"RECEIPT");
                    retire("healthy",history,moved);
                }
                if (exists("failure.txt")) retire("failure.txt",history,moved);
                if (exists(PROOF)) retire(PROOF,history,moved);
                check(Evidence.enabled(root),"DISABLED");
                retire("hold",history,moved);
            } catch (IOException | RuntimeException ex) {
                for (String name:moved.reversed()) {
                    try {
                        if (Files.notExists(dir.resolve(name),NOFOLLOW_LINKS))
                            Files.move(history.resolve(name),dir.resolve(name),ATOMIC_MOVE);
                    } catch (IOException restore) { ex.addSuppressed(restore); }
                }
                throw ex;
            }
            return null;
        });
    }
    private void retire(String name,Path history,List<String> moved) throws IOException {
        check(exists(name) && Files.notExists(history.resolve(name),NOFOLLOW_LINKS),"CHANGED");
        Files.move(dir.resolve(name),history.resolve(name),ATOMIC_MOVE);
        moved.add(name);
    }
}
