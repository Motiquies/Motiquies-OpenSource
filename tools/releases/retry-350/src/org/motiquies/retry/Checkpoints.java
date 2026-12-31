package org.motiquies.retry;

import java.io.IOException;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import static java.nio.file.StandardOpenOption.*;
import static java.nio.file.LinkOption.NOFOLLOW_LINKS;
import static org.motiquies.retry.Evidence.*;

/** Deliberately tiny local breadcrumbs. No URLs, arguments, paths, user data or stack traces. */
public final class Checkpoints {
    static final int CAP=96*1024;
    static final Set<String> EVENTS=Set.of("MIXIN","MOD","SETUP","CLIENT","TITLE","TITLE_LEFT",
        "TITLE_45","CORE_OK","CORE_DIFF","NO_RECEIPT","ACK_WRITTEN","ACK_OTHER","NO_COMMIT",
        "CONFIRMED","ROLLBACK","PREFETCH","PREFETCH_OK","PREFETCH_ERROR","PAUSED","RESUME",
        "REFUSED","OVERLAP","EXIT_REQUEST","CLOSE","END","ISSUE","PRESENT","UNREADABLE");
    static final AtomicReference<Fault> signal=new AtomicReference<>();
    static volatile boolean bridgeActive,bridgeReady;
    private static volatile Checkpoints shared;
    private static final String LOG="support.log";
    private final Path dir;
    private final String session;
    private final long zero=System.nanoTime();
    private FileChannel lease;
    private FileLock token;
    private boolean closeMarker;
    private final String prior;
    private final String focus;
    private final boolean relevant;
    private volatile boolean writable=true;

    static Instant processStart() {
        try { return Instant.ofEpochMilli(java.lang.management.ManagementFactory.getRuntimeMXBean().getStartTime()); }
        catch (RuntimeException|LinkageError e) { return Instant.now(); }
    }
    public static synchronized void early(Path root) {
        if (shared!=null) return;
        try {
            Checkpoints c=new Checkpoints(root.toRealPath().resolve(".motiquies-update"));
            shared=c;
            c.note("MIXIN");
            if (c.relevant) Runtime.getRuntime().addShutdownHook(new Thread(c::end,"Motiquies journal close"));
        } catch (IOException|RuntimeException|LinkageError ignored) { /* diagnostic only */ }
    }
    static Checkpoints get() { return shared; }
    Checkpoints(Path directory) throws IOException {
        dir=directory;
        session=UUID.randomUUID().toString().substring(0,8);
        boolean ok=Files.isDirectory(dir,NOFOLLOW_LINKS);
        relevant=ok && (Files.isRegularFile(dir.resolve("pending"),NOFOLLOW_LINKS)
            || Files.isRegularFile(dir.resolve("hold"),NOFOLLOW_LINKS)
            || Files.isRegularFile(dir.resolve("failure.txt"),NOFOLLOW_LINKS)
            || Files.isRegularFile(dir.resolve("committed"),NOFOLLOW_LINKS)
            || BRIDGE.equals(versionAt(dir.resolve("current")))
            || "3.4.3".equals(versionAt(dir.resolve("current"))) || "3.4.4".equals(versionAt(dir.resolve("current"))));
        prior=relevant?readPrior(dir):"NONE";
        focus=relevant?versionAt(dir.resolve("pending")):UNKNOWN;
        if (!relevant) return;
        try {
            Path p=dir.resolve("support-session.lock");
            if (!(Files.notExists(p,NOFOLLOW_LINKS) || Files.isRegularFile(p,NOFOLLOW_LINKS))) return;
            lease=FileChannel.open(p,CREATE,WRITE,NOFOLLOW_LINKS);
            token=lease.tryLock();
            if (token==null) note("OVERLAP");
        } catch (java.nio.channels.OverlappingFileLockException e) { note("OVERLAP"); }
        catch (IOException|SecurityException ignored) {}
    }

    /** Parse only event names and an optional approved reason. Never re-export an existing log line. */
    static String readPrior(Path dir) {
        String recent="NONE", stop="", sid="";
        try {
            for (String row:tail(dir.resolve(LOG)).split("\\R")) {
                String[] fields=row.split(" ");
                if (fields.length<5 || date(fields[0])==null || !fields[1].matches("[0-9a-f]{8}")
                    || !fields[2].matches("[0-9]{1,12}ms") || !EVENTS.contains(fields[3])) continue;
                if (!sid.equals(fields[1])) { sid=fields[1]; recent="NONE"; stop=""; }
                switch (fields[3]) {
                    case "CLOSE","EXIT_REQUEST" -> stop="+CLOSE";
                    case "END" -> { if (stop.isEmpty()) stop="+JVM_END"; }
                    case "PRESENT","REFUSED","ISSUE" -> { }
                    default -> recent=fields[3];
                }
            }
        } catch (IOException|RuntimeException ignored) {}
        return recent+stop;
    }
    /** Older launches of the already restored version are not the failed attempt. */
    static String failedAttempt(Path dir,Fault failure) {
        if (!failure.rollback() || UNKNOWN.equals(failure.target())) return "NONE";
        String sid="",last="NONE",close="",warning="",mismatch="";
        try {
            for (String row : tail(dir.resolve(LOG)).split("\\R")) {
                String[] v=row.split(" ");
                if (v.length<9 || !v[1].matches("[0-9a-f]{8}") || !EVENTS.contains(v[3])) continue;
                Instant time=date(v[0]);
                if (time==null || time.isAfter(failure.time())) continue;
                if (v[3].equals("RESUME") && row.endsWith(" scheduled=1")) {
                    sid="";last="NONE";warning="";close="";mismatch="";continue;
                }
                if (!v[4].equals("current="+failure.source()) || !v[5].equals("pending="+failure.target())) continue;
                if (!v[1].equals(sid)) {
                    sid=v[1];last="NONE";close="";warning="";mismatch="";
                }
                switch(v[3]) {
                    case "CLOSE","EXIT_REQUEST" -> close="+CLOSE";
                    case "END" -> {if (close.isEmpty()) close="+JVM_END";}
                    case "CORE_DIFF" -> mismatch="+CORE_DIFF";
                    case "OVERLAP","NO_COMMIT" -> warning="+"+v[3];
                    case "PRESENT","REFUSED","ISSUE" -> { }
                    default -> last=v[3];
                }
            }
        } catch (IOException|RuntimeException ignored) {}
        return last+mismatch+warning+close;
    }
    String failedAttempt(Fault issue) { return failedAttempt(dir,issue); }
    String prior() { return prior; }
    String id() { return session; }
    boolean available() { return relevant && writable; }
    boolean anotherInstance() { return lease!=null && token==null; }
    String pending() { return focus; }
    static String summary(Path dir) throws IOException {
        boolean committed=Files.isRegularFile(dir.resolve("committed"),NOFOLLOW_LINKS);
        boolean held=Files.isRegularFile(dir.resolve("hold"),NOFOLLOW_LINKS);
        return "current="+versionAt(dir.resolve("current"))+" pending="+versionAt(dir.resolve("pending"))
                +" commit="+(committed?1:0)+" ack="+versionAt(dir.resolve("healthy"))+" hold="+(held?1:0);
    }
    void note(String event) { note(event,""); }
    synchronized void note(String event,String detail) {
        if (!relevant || !EVENTS.contains(event) || !detail.matches("[A-Za-z0-9._=+?,/ \\-]{0,200}")) return;
        if (event.equals("CLOSE")) closeMarker=true;
        try {
            if (!Files.isDirectory(dir,NOFOLLOW_LINKS)) throw new IOException();
            Path log=dir.resolve(LOG);
            String row=Instant.now()+" "+session+" "+Math.max(0,(System.nanoTime()-zero)/1_000_000)
                +"ms "+event+" "+summary(dir)+(detail.isEmpty()?"":" "+detail)+"\n";
            if (!Files.notExists(log,NOFOLLOW_LINKS)) {
                if (!Files.isRegularFile(log,NOFOLLOW_LINKS)) throw new IOException();
                if (Files.size(log)+row.length()>CAP) {
                    Path old=dir.resolve("support.previous.log");
                    if (!(Files.notExists(old,NOFOLLOW_LINKS) || Files.isRegularFile(old,NOFOLLOW_LINKS))) throw new IOException();
                    Files.move(log,old,StandardCopyOption.REPLACE_EXISTING);
                }
            }
            Files.writeString(log,row,StandardCharsets.US_ASCII,CREATE,APPEND,NOFOLLOW_LINKS);
            writable=true;
        } catch (IOException|RuntimeException ex) { writable=false; }
    }
    synchronized void end() {
        note("END",closeMarker?"game_close=1":"game_close=0");
        if (token!=null) try { token.close(); } catch (IOException ignored) {}
        if (lease!=null) try { lease.close(); } catch (IOException ignored) {}
    }
    static void noteEvent(String event,String detail) {
        var c=shared;
        if (c!=null) c.note(event,detail);
    }
    public static void bridge(String line) {
        if (line==null || line.length()>100) return;
        bridgeReady=line.equals("READY");
        if (bridgeReady || line.equals("PAUSED")) {
            bridgeActive=false;
            signal.set(null);
            noteEvent(line.equals("READY")?"PREFETCH_OK":"PAUSED","");
        } else if (line.startsWith("ERROR ")) {
            bridgeActive=false;
            String[] parts=line.split(" ");
            if (parts.length!=3 || !stage(parts[1]) || !validCode(parts[2])) return;
            if (!Set.of("HOLD","BUSY","RECEIPT","ROLLBACK").contains(parts[2])) {
                signal.set(new Fault(Instant.now(),parts[1],parts[2],BRIDGE,RELEASE));
                noteEvent("PREFETCH_ERROR",parts[1]+"/"+parts[2]);
            }
        } else if (Set.of("CHECK","INDEX","ENGINE","VERIFY").contains(line)) {
            bridgeActive=true;
            signal.set(null);
            noteEvent("PREFETCH",line);
        }
    }
}
