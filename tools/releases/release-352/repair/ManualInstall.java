package org.motiquies.retry;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.channels.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.*;
import java.time.Instant;
import java.util.*;
import java.util.function.BooleanSupplier;
import java.util.zip.ZipFile;
import static java.nio.charset.StandardCharsets.UTF_8;
import static java.nio.file.LinkOption.NOFOLLOW_LINKS;
import static java.nio.file.StandardOpenOption.*;
import static java.nio.file.StandardCopyOption.*;

/** Only retire a proven rollback that a later complete manual installation has superseded.
 * No downloads, update execution, private preferences or deletion of prior backups here.
 * All historical targets and installed inputs are pinned by the build, not supplied by the instance. */
final class ManualInstall {
    static final String VERSION = "@VERSION@";
    static final int MOD_COUNT = @MOD_COUNT@, CORE_COUNT = @CORE_COUNT@;
    private static final String MANIFEST = "@MANIFEST@";
    private static final String CORE = "@CORE@";
    private static final String SELF = "@SELF@";
    private static final String STATE = ".motiquies-update";
    private static final Set<String> UNSETTLED = Set.of(
            "pending", "healthy", "committed", "retry-paused.txt", "plan.txt");

    private final Path root, dir;
    private final Map<String, Item> expected = new LinkedHashMap<>();
    private final Map<String, Route> historical = new HashMap<>();
    private final byte[] manifest;
    private final BooleanSupplier session;
    private final List<Stamp> checked = new ArrayList<>();

    private record Item(long length, String digest) {}
    private record Route(String source, String target, String mode, String journal, String engine,
                         Map<String, Item> stage) {}
    private record Proof(Route route, String current, String events, String failure) {}

    private record Stamp(Path item, long bytes, FileTime modified, Object identity) {
        static Stamp of(Path item) throws IOException {
            var attrs = Files.readAttributes(item, BasicFileAttributes.class, NOFOLLOW_LINKS);
            require(attrs.isRegularFile(), "NOT_REGULAR");
            return new Stamp(item, attrs.size(), attrs.lastModifiedTime(), attrs.fileKey());
        }
        void verify() throws IOException {
            require(equals(of(item)), "RACE");
        }
    }

    private static final class Refused extends IOException {
        final String why;
        Refused(String reason) { super(reason); why = reason; }
    }
    private static void require(boolean yes, String why) throws Refused {
        if (!yes) throw new Refused(why);
    }
    private static byte[] resource(String name) throws IOException {
        try (var in = ManualInstall.class.getResourceAsStream("/" + name)) {
            require(in != null, "RECEIPT");
            return in.readAllBytes();
        }
    }
    private static String[] columns(String line, int count) throws IOException {
        String[] fields = line.split("\t", -1);
        require(fields.length == count, "RECEIPT");
        return fields;
    }
    private static String clean(String s) throws IOException {
        require((s.matches("(?:mods|kubejs|licenses)/(?:[A-Za-z0-9_.+-]+/)*[A-Za-z0-9_.+-]+")
                || s.matches("mods/[^/\\\\:\\p{Cntrl}]+\\.jar"))
                && !s.contains("..") && !s.contains("/./"), "PATH");
        return s;
    }
    /** Only registered older stable targets are eligible. Never infer precedence from folder names. */
    private static boolean older(String target) {
        if (!target.matches("[0-9]{1,4}\\.[0-9]{1,4}\\.[0-9]{1,4}")) return false;
        String[] a = target.split("\\."), b = VERSION.split("\\.");
        for (int i = 0; i < 3; i++) {
            int n = Integer.compare(Integer.parseInt(a[i]), Integer.parseInt(b[i]));
            if (n != 0) return n < 0;
        }
        return false;
    }

    private ManualInstall(Path game, BooleanSupplier owner) throws IOException {
        root = game.toRealPath();
        dir = root.resolve(STATE);
        session = owner;
        manifest = resource(MANIFEST);
        for (String line : new String(manifest, UTF_8).lines().toList()) {
            switch (line.charAt(0)) {
                case 'V' -> require(line.equals("V\t" + VERSION), "VERSION");
                case 'F' -> {
                    String[] v = columns(line, 4);
                    require(expected.put(clean(v[1]), new Item(Long.parseLong(v[2]), v[3])) == null, "RECEIPT");
                }
                case 'R' -> {
                    String[] v = columns(line, 6);
                    var route = new Route(v[1], v[2], v[3], v[4], v[5], new TreeMap<>());
                    require(older(route.target) && historical.put(route.journal, route) == null, "TARGET");
                }
                case 'S' -> {
                    String[] v = columns(line, 5);
                    var route = historical.get(v[1]);
                    require(route != null && route.stage.put(clean(v[2]), new Item(Long.parseLong(v[3]), v[4])) == null,
                            "RECEIPT");
                }
                default -> throw new Refused("RECEIPT");
            }
        }
        require(expected.size() == MOD_COUNT && !historical.isEmpty(), "RECEIPT");
    }

    static Map<String, String> core() throws IOException {
        var result = new LinkedHashMap<String, String>();
        for (String row : new String(resource(CORE), UTF_8).lines().toList()) {
            String[] v = columns(row, 2);
            require(result.put(v[0], v[1]) == null, "RECEIPT");
        }
        require(result.size() == CORE_COUNT, "RECEIPT");
        return result;
    }

    private static boolean missing(Path p) { return Files.notExists(p, NOFOLLOW_LINKS); }
    private static boolean directory(Path p) { return Files.isDirectory(p, NOFOLLOW_LINKS); }

    private static byte[] read(Path p, int limit) throws IOException {
        require(Files.isRegularFile(p, NOFOLLOW_LINKS), "MISSING");
        try (var in = Files.newInputStream(p, READ, NOFOLLOW_LINKS)) {
            byte[] bytes = in.readNBytes(limit + 1);
            require(bytes.length <= limit, "SIZE");
            return bytes;
        }
    }
    private static String text(Path p, int limit) throws IOException {
        return new String(read(p, limit), UTF_8);
    }
    static boolean enabled(Path root) {
        Path config = root.resolve("config"), flag = config.resolve("motiquies-auto-update.txt");
        try {
            return missing(config) || directory(config) && (missing(flag) || text(flag, 31).strip().equals("on"));
        } catch (IOException | SecurityException ex) {
            return false;
        }
    }
    static boolean eligible(Path root) {
        Path d = root.resolve(STATE);
        return directory(d) && Files.isRegularFile(d.resolve("hold"), NOFOLLOW_LINKS)
                && Files.isRegularFile(d.resolve("journal.tsv"), NOFOLLOW_LINKS);
    }
    private void guards() throws IOException {
        require(session.getAsBoolean(), "OVERLAP");
        require(directory(dir) && directory(root.resolve("mods")), "PATH");
        require(enabled(root), "DISABLED");
        for (String key : UNSETTLED) require(missing(dir.resolve(key)), "PENDING");
        require(read(dir.resolve("hold"), 0).length == 0, "HOLD");
    }
    private static MessageDigest sha() {
        try { return MessageDigest.getInstance("SHA-256"); }
        catch (NoSuchAlgorithmException impossible) { throw new AssertionError(impossible); }
    }
    private static String hex(byte[] b) { return HexFormat.of().formatHex(b); }
    private static String digest(InputStream in, long length) throws IOException {
        byte[] buffer = new byte[65536];
        var checksum = sha();
        int n;
        while ((n = in.read(buffer)) != -1) {
            length -= n;
            require(length >= 0, "SIZE");
            checksum.update(buffer, 0, n);
        }
        require(length == 0, "SIZE");
        return hex(checksum.digest());
    }

    /** The embedded table cannot hash itself. Bind it to this class's table and hash every other entry. */
    private String selfDigest(Path jar) throws IOException {
        var hashes = new TreeMap<String, String>();
        boolean found = false;
        try (var zip = new ZipFile(jar.toFile())) {
            require(zip.size() < 300, "JAR");
            var entries = zip.entries();
            long total = 0;
            while (entries.hasMoreElements()) {
                var entry = entries.nextElement();
                long length = entry.getSize();
                require(length >= 0 && (total += length) < 4194304, "JAR");
                String name = entry.getName();
                try (var in = zip.getInputStream(entry)) {
                    if (name.equals(MANIFEST)) {
                        require(!found && length == manifest.length && Arrays.equals(in.readAllBytes(), manifest), "SELF");
                        found = true;
                    } else {
                        require(hashes.put(name, digest(in, length)) == null, "DUPLICATE");
                    }
                }
            }
        }
        require(found, "SELF");
        var sum = sha();
        hashes.forEach((name, hash) -> sum.update((name + "\t" + hash + "\n").getBytes(UTF_8)));
        return hex(sum.digest());
    }
    private void check(Path path, Item item, boolean ownJar) throws IOException {
        Stamp mark = Stamp.of(path);
        String actual;
        if (ownJar) {
            require(item.length == -1 && mark.bytes < 4194304, "SELF");
            actual = selfDigest(path);
        } else {
            require(mark.bytes == item.length, "SIZE");
            try (var in = Files.newInputStream(path, READ, NOFOLLOW_LINKS)) {
                actual = digest(in, item.length);
            }
        }
        require(item.digest.equals(actual), "DIGEST");
        remember(mark);
    }
    private void remember(Stamp mark) throws IOException {
        mark.verify();
        checked.add(mark);
    }
    private static Set<String> files(Path tree) throws IOException {
        require(directory(tree), "PATH");
        var result = new TreeSet<String>();
        try (var walk = Files.walk(tree, 5)) {
            var items = walk.limit(257).toList();
            require(items.size() <= 256, "TREE");
            for (Path p : items) {
                if (directory(p)) {
                    require(p.getNameCount() - tree.getNameCount() < 5, "TREE");
                    continue;
                }
                require(Files.isRegularFile(p, NOFOLLOW_LINKS), "TREE");
                result.add(tree.relativize(p).toString().replace('\\', '/'));
            }
        }
        return result;
    }

    private static String eventBody(String row) throws IOException {
        int pos = row.indexOf(' ');
        require(pos > 0 && pos <= 35 && row.charAt(pos - 1) == 'Z', "TIME");
        Instant.parse(row.substring(0, pos));
        return row.substring(pos + 1);
    }
    private void verifyHistory(Route r, String events, String failure) throws IOException {
        List<String> rows = events.lines().toList();
        int n = rows.size();
        require(n >= 3 && eventBody(rows.get(n - 1)).equals("restored"), "EVENT");
        if (r.mode.equals("legacy")) {
            require(failure.isEmpty() && missing(dir.resolve("failure.txt")), "FAILURE");
            require(eventBody(rows.get(n - 2)).equals("MQ1 applied"), "EVENT");
            boolean confirmed = false;
            for (int i = n - 3; i >= 0; i--) {
                String body = eventBody(rows.get(i));
                if (body.equals("confirmed " + r.source)) { confirmed = true; break; }
                require(body.matches("received [0-9]+|feed [a-zA-Z0-9_$]+"), "EVENT");
            }
            Path saved = dir.resolve("saved-" + r.source);
            require(confirmed && directory(saved)
                    && text(saved.resolve("healthy"), 128).equals(r.source + "\n")
                    && read(saved.resolve("committed"), 0).length == 0, "OLD_VERSION");
        } else {
            require(r.mode.equals("native"), "ROUTE");
            String record = "ROLLBACK NO_CONFIRMATION " + r.source + " " + r.target + " Rollback";
            require(eventBody(failure.strip()).equals(record)
                    && eventBody(rows.get(n - 2)).equals("failed " + failure.strip()), "FAILURE");
            // 3.5.0 omits the version pair here. The digest-pinned journal and two matching
            // native failure records above identify the route in both formats.
            String applied = eventBody(rows.get(n - 3));
            require(applied.equals("MQ1 applied")
                    || applied.equals(r.source + " -> " + r.target + " MQ1 applied"), "EVENT");
        }
    }

    private Proof inspect() throws IOException {
        guards();
        String journal = hex(sha().digest(read(dir.resolve("journal.tsv"), 96 * 1024)));
        Route route = historical.get(journal);
        require(route != null && !route.stage.isEmpty() && older(route.target), "UNKNOWN_ROUTE");
        String current = text(dir.resolve("current"), 128);
        require(current.strip().equals(route.source) || current.strip().equals(VERSION), "CURRENT");
        String events = text(dir.resolve("events.log"), 1024 * 1024);
        String failure = missing(dir.resolve("failure.txt")) ? "" : text(dir.resolve("failure.txt"), 512);
        verifyHistory(route, events, failure);
        require(files(dir.resolve("backup")).isEmpty(), "BACKUP");
        require(files(dir.resolve("stage")).equals(route.stage.keySet()), "STAGE");
        return new Proof(route, current, hex(sha().digest(events.getBytes(UTF_8))), failure);
    }

    private void verifyFiles(Route route) throws IOException {
        Path engine = dir.resolve("engine.bin");
        var e = Stamp.of(engine);
        require(e.bytes < 65536, "ENGINE");
        check(engine, new Item(e.bytes, route.engine), false);
        for (var entry : route.stage.entrySet())
            check(dir.resolve("stage").resolve(entry.getKey()), entry.getValue(), false);
        for (var entry : expected.entrySet()) {
            if (Thread.currentThread().isInterrupted()) throw new Refused("INTERRUPTED");
            String name = entry.getKey();
            require(name.startsWith("mods/") && name.indexOf('/', 5) < 0, "PATH");
            check(root.resolve(name), entry.getValue(), name.equals(SELF));
        }
    }
    private static void save(Path file, String text) throws IOException {
        try (var channel = FileChannel.open(file, CREATE_NEW, WRITE, NOFOLLOW_LINKS)) {
            ByteBuffer bytes = UTF_8.encode(text);
            while (bytes.hasRemaining()) channel.write(bytes);
            channel.force(true);
        }
    }
    private void commit(Proof proof) throws IOException {
        Path archive = Files.createTempDirectory(dir, "manual-recovery-");
        save(archive.resolve("current.before"), proof.current);
        save(archive.resolve("proof.txt"), Instant.now()+" MANUAL_INSTALL source="+proof.route.source
                +" target="+proof.route.target+" installed="+VERSION+" journal="+proof.route.journal
                +" core="+CORE_COUNT+" managed="+MOD_COUNT+"\n");
        Path after = archive.resolve("current.new");
        Path current = dir.resolve("current");
        Path undo = archive.resolve("current.undo");
        boolean changed = !proof.current.strip().equals(VERSION);
        if (changed) {
            save(after, VERSION + "\n");
            save(undo, proof.current);
        }
        require(inspect().equals(proof), "CHANGED");
        for (var mark : checked) mark.verify();
        guards();
        if (changed) Files.move(after, current, ATOMIC_MOVE, REPLACE_EXISTING);
        // The only commit point is moving hold. A crash before this still leaves a valid paused state.
        try {
            guards();
            Files.move(dir.resolve("hold"), archive.resolve("hold"), ATOMIC_MOVE);
        } catch (IOException | RuntimeException ex) {
            if (changed && missing(archive.resolve("hold"))) Files.move(undo, current, ATOMIC_MOVE, REPLACE_EXISTING);
            throw ex;
        }
        // Leave unrelated data and all saved-* trees untouched. An interrupted archive is non-fatal.
        for (String key : List.of("failure.txt", "journal.tsv", "stage", "engine.bin")) {
            Path item = dir.resolve(key);
            try {
                if (!missing(item)) Files.move(item, archive.resolve(key), ATOMIC_MOVE);
            } catch (IOException | RuntimeException ignored) { /* keep old metadata in place */ }
        }
    }
    private String run(Map<String, String> loaded) throws IOException {
        require(core().equals(loaded), "CORE");
        remember(Stamp.of(dir.resolve("hold")));
        Proof proof = inspect();
        verifyFiles(proof.route);
        Path lock = dir.resolve("lock");
        require(Files.isRegularFile(lock, NOFOLLOW_LINKS), "LOCK");
        try (var channel = FileChannel.open(lock, WRITE, NOFOLLOW_LINKS); var token = channel.tryLock()) {
            require(token != null, "BUSY");
            commit(proof);
            return "RECOVERED";
        }
    }
    static String reconcile(Path game, Map<String, String> loaded, BooleanSupplier owner) {
        try {
            if (!eligible(game)) return "NO_EVIDENCE";
            return new ManualInstall(game, owner).run(loaded);
        } catch (Refused ex) { return ex.why; }
        catch (OverlappingFileLockException ex) { return "BUSY"; }
        catch (IOException | RuntimeException ex) { return "IO"; }
    }
}
