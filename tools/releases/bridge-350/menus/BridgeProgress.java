package org.motiquies.menus;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Consumer;
import java.util.zip.ZipInputStream;

/** Owns the immutable UI snapshot. Every disk read and network operation runs off the render thread. */
final class BridgeProgress {
    record View(String stage, String code, int index, int count, long done, long total) {
        boolean ready() { return stage.equals("READY"); }
        boolean error() { return !code.isEmpty(); }
        boolean paused() { return stage.equals("PAUSED"); }
        int percent() {
            if (ready()) return 100;
            if (stage.equals("VERIFY")) return 99;
            return total == 0 ? 0 : (int) Math.clamp(done * 100 / total, 0, 99);
        }
        boolean retryable() {
            return error() && !Set.of("HOLD","ROLLBACK","RECEIPT","CUSTOM","LOCAL_CONFLICT","RECOVERY").contains(code);
        }
        String diagnostic() {
            return "Motiquies bridge " + PackUpdate.LOCAL + " -> " + PackUpdate.TARGET + " / " + stage
                    + (error() ? " " + code : "") + " / " + index + "/" + count + " / " + done + "/" + total;
        }
    }

    private static final AtomicBoolean RUNNING = new AtomicBoolean();
    static volatile boolean started;
    static volatile View view = empty("CHECK", "");

    private static View empty(String stage, String code) { return new View(stage, code, 0, 0, 0, 0); }

    private static void set(String value) {
        String[] fields = value.split(" ");
        View p = view;
        view = switch (fields[0]) {
            case "DOWNLOAD" -> new View("DOWNLOAD", "", Integer.parseInt(fields[1]), Integer.parseInt(fields[2]),
                    Long.parseLong(fields[4]), Long.parseLong(fields[3]));
            case "ERROR" -> new View(fields[1], fields[2], p.index, p.count, p.done, p.total);
            default -> new View(fields[0], "", p.index, p.count, p.done, p.total);
        };
    }

    static boolean start(Path game) {
        if (!RUNNING.compareAndSet(false, true)) return false;
        view = empty("CHECK", "");
        started = true;
        Thread loader = new Thread(() -> {
            String phase = "LOCAL";
            Path state = game.resolve(".motiquies-update");
            try {
                if (!UpdatePreference.enabled(game)) { set("PAUSED"); return; }
                if (!Files.isDirectory(state, LinkOption.NOFOLLOW_LINKS)) { set("ERROR LOCAL RECEIPT"); return; }
                if (!Files.notExists(state.resolve("hold"), LinkOption.NOFOLLOW_LINKS)) {
                    set("ERROR ROLLBACK HOLD"); return;
                }
                if (Files.exists(state.resolve("pending"), LinkOption.NOFOLLOW_LINKS)
                        && !Files.isRegularFile(state.resolve("healthy"), LinkOption.NOFOLLOW_LINKS)) {
                    set("ERROR LOCAL RECEIPT"); return;
                }
                // Never promise a fresh download will repair a conflict in the live instance.
                Path failure = state.resolve("failure.txt");
                if (Files.isRegularFile(failure, LinkOption.NOFOLLOW_LINKS) && Files.size(failure) < 512) {
                    String[] parts = Files.readString(failure).strip().split(" ");
                    if (parts.length >= 5 && parts[3].equals(PackUpdate.LOCAL)
                            && Set.of("LOCAL","VERIFY","INSTALL","RECOVERY").contains(parts[1])
                            && Set.of("LOCAL_CONFLICT","RECOVERY","ERROR").contains(parts[2])) {
                        set("ERROR " + parts[1] + " LOCAL_CONFLICT"); return;
                    }
                }
                phase = "WORKER";
                if (!UpdaterBootstrapMigration.prepare(game)) { set("ERROR WORKER CUSTOM"); return; }
                phase = "INDEX";
                // Use precisely the same implementation at prefetch and at boot. No file from
                // the network or from the writeable cache can enter this class loader.
                var loaderBytes = new Payload(UpdaterBootstrapMigration.bootstrap());
                var prepare = loaderBytes.loadClass("org.motiquies.update.Prefetch")
                        .getMethod("prepare", Path.class, Consumer.class);
                prepare.invoke(null, game, (Consumer<String>)BridgeProgress::set);
            } catch (Exception | LinkageError e) {
                set("ERROR " + phase + " ERROR");
                System.getLogger("Motiquies").log(System.Logger.Level.WARNING, view.diagnostic(), e);
            } finally {
                RUNNING.set(false);
                System.getLogger("Motiquies").log(System.Logger.Level.INFO, view.diagnostic());
                try {
                    Path log = state.resolve("events.log");
                    if (Files.isDirectory(state, LinkOption.NOFOLLOW_LINKS) &&
                            (Files.notExists(log, LinkOption.NOFOLLOW_LINKS) ||
                             Files.isRegularFile(log, LinkOption.NOFOLLOW_LINKS) && Files.size(log) < 262144)) {
                        Files.writeString(log, java.time.Instant.now() + " " + view.diagnostic() + "\n",
                                StandardOpenOption.CREATE, StandardOpenOption.APPEND, LinkOption.NOFOLLOW_LINKS);
                    }
                } catch (IOException ignored) {}
            }
        }, "Motiquies bridge prefetch");
        loader.setDaemon(true);
        loader.setPriority(Thread.MIN_PRIORITY);
        loader.start();
        return true;
    }

    private static final class Payload extends ClassLoader {
        private final Map<String,byte[]> classes = new HashMap<>();
        Payload(byte[] jar) throws IOException {
            super(ClassLoader.getPlatformClassLoader());
            try (var zip = new ZipInputStream(new ByteArrayInputStream(jar))) {
                for (var e = zip.getNextEntry(); e != null; e = zip.getNextEntry()) {
                    String name = e.getName();
                    if (!name.startsWith("org/motiquies/") || !name.endsWith(".class")) continue;
                    classes.put(name.substring(0, name.length()-6).replace('/','.'), zip.readAllBytes());
                }
            }
        }
        @Override protected Class<?> findClass(String name) throws ClassNotFoundException {
            byte[] b = classes.get(name);
            if (b == null) throw new ClassNotFoundException(name);
            return defineClass(name, b, 0, b.length);
        }
    }
}
