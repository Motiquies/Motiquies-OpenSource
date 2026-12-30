package org.motiquies.menus;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Upgrade only a known, unmodified bootstrap after the bridge has proved healthy.
 * This class must also work in a standalone Windows helper without game libraries.
 */
public final class UpdaterBootstrapMigration {
    private static final AtomicBoolean SCHEDULED = new AtomicBoolean();
    private static final String CHANNEL = "3.4.5";
    private static final String NAME = "motiquies-updater.jar";
    private static final String CURRENT = "@UPDATER_SHA256@";
    private static final Set<String> LEGACY = Set.of("e48016f630ebc3e08cc2cd722c80832970963bc2eb565a2b2c20d1e0db8c60e4",
        "4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9",
        "880482f035d03a039f1b02179b8ae660590ac9b123f1b4d7c9487f4d48523476",
        "524210631f539df9b77c20ec670acf4ca1797261294e3ebb496c46800996cecc"
    );
    private static final LinkOption NOFOLLOW = LinkOption.NOFOLLOW_LINKS;
    private static final System.Logger LOG = System.getLogger(UpdaterBootstrapMigration.class.getName());

    private UpdaterBootstrapMigration() {}

    private static void failed(Path root,Exception e) {
        try {
            Path dir=state(root);
            if(!directDirectory(dir))return;
            String report=java.time.Instant.now()+" WORKER ERROR "+CHANNEL+" ? "+e.getClass().getSimpleName()+"\n";
            installAtomically(dir.resolve("failure.txt"),report.getBytes(java.nio.charset.StandardCharsets.UTF_8),true);
            Path log=dir.resolve("events.log");
            if(Files.notExists(log,NOFOLLOW)||Files.isRegularFile(log,NOFOLLOW)&&Files.size(log)<262144)
                Files.writeString(log,report,java.nio.file.StandardOpenOption.CREATE,java.nio.file.StandardOpenOption.APPEND,NOFOLLOW);
        }catch(Exception ignored){}
    }
    static boolean prepare(Path gameDirectory) throws Exception {
        Path root = gameDirectory.toRealPath();
        Path updater = installed(root);
        if (!directDirectory(state(root)) || !directDirectory(root.resolve("mods"))
            || !transitionReady(state(root)) || !Files.isRegularFile(updater, NOFOLLOW)
            || Files.size(updater) > 262144) return false;
        if (CURRENT.equals(hash(Files.readAllBytes(updater)))) return true;
        if (!eligible(root)) return false;
        // Android launchers may end the process without running shutdown hooks.
        // Renaming a verified file here does not change classes in this JVM.
        if (!windows()) return replace(root);
        if (SCHEDULED.get()) return true;
        Path runtime = Path.of(System.getProperty("java.home"), "bin", "javaw.exe");
        if (!Files.isRegularFile(runtime)) throw new IOException("Java launcher is unavailable");
        Path worker = prepareWorker(root);
        if (SCHEDULED.compareAndSet(false, true)) {
            try {
                Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                    try {
                        if (eligible(root) && worker.equals(prepareWorker(root))) startWindowsWorker(root, runtime, worker);
                    } catch (Exception ex) { failed(root,ex); }
                }, "Motiquies verified updater replacement"));
            } catch (RuntimeException ex) { SCHEDULED.set(false); throw ex; }
        }
        return true;
    }

    static byte[] bootstrap() throws Exception {
        byte[] payload = resource("/motiquies-bootstrap/updater.jar", 262144);
        if (!CURRENT.equals(hash(payload))) throw new IOException("Updater digest mismatch");
        return payload;
    }

    private static boolean windows() {
        return System.getProperty("os.name", "").toLowerCase(Locale.ROOT).startsWith("windows");
    }

    private static boolean directDirectory(Path dir) throws IOException {
        return Files.isDirectory(dir, NOFOLLOW) && dir.toRealPath().equals(dir);
    }

    private static boolean smallEquals(Path file, String expected) throws IOException {
        return Files.isRegularFile(file, NOFOLLOW) && Files.size(file) < 64
            && Files.readString(file).strip().equals(expected);
    }

    private static Path state(Path root) {
        return root.resolve(".motiquies-update");
    }

    private static Path installed(Path root) {
        return root.resolve("mods").resolve(NAME);
    }

    private static boolean transitionReady(Path state) throws Exception {
        Path current = state.resolve("current");
        Path pending = state.resolve("pending");
        if (Files.notExists(pending, NOFOLLOW)) return smallEquals(current, CHANNEL);
        return (smallEquals(current,"3.4.3") || smallEquals(current,"3.4.4") || smallEquals(current,CHANNEL))
            && smallEquals(pending, CHANNEL)
            && Files.isRegularFile(state.resolve("committed"), NOFOLLOW)
            && smallEquals(state.resolve("healthy"), CHANNEL);
    }

    private static boolean eligible(Path root) throws Exception {
        Path state = state(root);
        Path config = root.resolve("config");
        Path option = config.resolve("motiquies-auto-update.txt");
        if (!(Files.notExists(config, NOFOLLOW) || directDirectory(config))) return false;
        if (!(Files.notExists(option, NOFOLLOW) || smallEquals(option, "on"))) return false;
        return directDirectory(state) && directDirectory(root.resolve("mods"))
            && transitionReady(state)
            && Files.notExists(state.resolve("hold"), NOFOLLOW)
            && Files.isRegularFile(installed(root), NOFOLLOW)
            && Files.size(installed(root)) <= 262144
            && LEGACY.contains(hash(Files.readAllBytes(installed(root))));
    }

    private static String hash(byte[] data) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(data));
    }

    private static byte[] resource(String name, int maxSize) throws IOException {
        try (var stream = UpdaterBootstrapMigration.class.getResourceAsStream(name)) {
            if (stream == null) throw new IOException("Missing resource " + name);
            byte[] data = stream.readNBytes(maxSize + 1);
            if (data.length == 0 || data.length > maxSize) throw new IOException("Invalid size of " + name);
            return data;
        }
    }

    private static void writeDurably(Path file, byte[] data) throws IOException {
        try (var out = FileChannel.open(file, StandardOpenOption.WRITE, NOFOLLOW)) {
            ByteBuffer input = ByteBuffer.wrap(data);
            while (input.hasRemaining()) out.write(input);
            out.force(true);
        }
    }

    private static void installAtomically(Path target, byte[] data, boolean replace) throws IOException {
        Path temporary = Files.createTempFile(target.getParent(), ".motiquies-bootstrap-", ".tmp");
        try {
            writeDurably(temporary, data);
            if (replace) {
                Files.move(temporary, target, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
            } else {
                Files.move(temporary, target, StandardCopyOption.ATOMIC_MOVE);
            }
        } finally {
            Files.deleteIfExists(temporary);
        }
    }

    static boolean replace(Path root) throws Exception {
        if (!eligible(root)) return false;
        Path lockFile = state(root).resolve("lock");
        try (var channel = FileChannel.open(lockFile, StandardOpenOption.CREATE, StandardOpenOption.WRITE, NOFOLLOW);
             var lock = channel.tryLock()) {
            if (lock == null || !eligible(root)) return false;
            byte[] replacement = resource("/motiquies-bootstrap/updater.jar", 262144);
            if (!CURRENT.equals(hash(replacement))) throw new IOException("Updater digest mismatch");
            Path updater = installed(root);
            byte[] original = Files.readAllBytes(updater);
            String originalHash = hash(original);
            if (!LEGACY.contains(originalHash)) return false;
            Path backup = state(root).resolve("updater-before-" + originalHash + ".jar.bak");
            if (Files.notExists(backup, NOFOLLOW)) installAtomically(backup, original, false);
            if (!Files.isRegularFile(backup, NOFOLLOW) || Files.size(backup) != original.length
                || !originalHash.equals(hash(Files.readAllBytes(backup)))) {
                throw new IOException("Updater backup validation failed");
            }
            if (!eligible(root) || !originalHash.equals(hash(Files.readAllBytes(updater)))) return false;
            installAtomically(updater, replacement, true);
            if (!CURRENT.equals(hash(Files.readAllBytes(updater)))) throw new IOException("Updater read-back mismatch");
            LOG.log(System.Logger.Level.INFO, "Motiquies updater migration completed");
            return true;
        }
    }

    private static Path prepareWorker(Path root) throws Exception {
        Path worker = state(root).resolve("bootstrap-migration-worker-345r1.jar");
        byte[] payload = resource("/motiquies-bootstrap/worker.jar", 524288);
        if (Files.notExists(worker, NOFOLLOW)) installAtomically(worker, payload, false);
        if (!Files.isRegularFile(worker, NOFOLLOW) || Files.size(worker) != payload.length
            || !hash(payload).equals(hash(Files.readAllBytes(worker)))) {
            throw new IOException("Updater migration worker validation failed");
        }
        return worker;
    }

    private static void startWindowsWorker(Path root, Path runtime, Path worker) throws Exception {
        new ProcessBuilder(runtime.toString(), "-cp", worker.toString(),
            UpdaterBootstrapMigration.class.getName(), root.toString(),
            Long.toString(ProcessHandle.current().pid()))
            .redirectOutput(ProcessBuilder.Redirect.DISCARD)
            .redirectError(ProcessBuilder.Redirect.DISCARD)
            .start();
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("Expected game directory and parent process ID");
        Path root = Path.of(args[0]).toRealPath();
        try {
        ProcessHandle parent = ProcessHandle.of(Long.parseLong(args[1])).orElse(null);
        if (parent != null) parent.onExit().get(90, TimeUnit.SECONDS);
        if (!replace(root) && eligible(root)) throw new IOException("Updater busy");
        }catch(Exception e){failed(root,e);throw e;}
    }
}
