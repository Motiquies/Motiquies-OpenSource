package org.motiquies.retry;

import java.io.IOException;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.*;
import static java.nio.file.StandardOpenOption.WRITE;

/** Runs only on an isolated synthetic instance. Historical stage files are never on the class path. */
public final class ManualProbe {
    private static void check(boolean test, String reason) {
        if (!test) throw new AssertionError(reason);
    }
    private static final Path ROOT = Path.of(".").toAbsolutePath().normalize();
    private static final Path DIR = ROOT.resolve(".motiquies-update");
    private static final Path FLAG = ROOT.resolve("config/motiquies-auto-update.txt");
    private static String current;
    private static int rejected;
    private static Map<String, String> core;
    private static String run() { return ManualInstall.reconcile(ROOT, core, () -> true); }

    private static void blocked(String observed, String reason) throws IOException {
        check(reason.equals(observed), "Expected " + reason + " but got " + observed);
        check(current.equals(Files.readString(DIR.resolve("current"))), "Current changed");
        check(Files.isRegularFile(DIR.resolve("hold")), "Rollback protection lost");
        rejected++;
    }
    private static void changed(String key, String value, String reason) throws Exception {
        Path file = DIR.resolve(key);
        byte[] prior = Files.exists(file) ? Files.readAllBytes(file) : null;
        Files.writeString(file, value);
        blocked(run(), reason);
        if (prior == null) Files.delete(file);
        else Files.write(file, prior);
    }
    private static void negative() throws Exception {
        blocked(ManualInstall.reconcile(ROOT, core, () -> false), "OVERLAP");
        for (String id : List.copyOf(core.keySet())) {
            String before = core.remove(id);
            blocked(run(), "CORE");
            core.put(id, before + "-wrong");
            blocked(run(), "CORE");
            core.put(id, before);
        }
        Files.writeString(FLAG, "off\n");
        blocked(run(), "DISABLED");
        check(Files.readString(FLAG).equals("off\n"), "Switched on");
        Files.writeString(FLAG, "true?\n");
        blocked(run(), "DISABLED");
        Files.writeString(FLAG, "on\n");
        for (String key : List.of("pending", "committed", "healthy", "retry-paused.txt", "plan.txt"))
            changed(key, "", "PENDING");
        changed("hold", "manual", "SIZE");
        changed("failure.txt", "2026-10-22T10:00:00Z ROLLBACK NO_CONFIRMATION 3.5.1 3.5.2 Rollback", "FAILURE");
        changed("journal.tsv", Files.readString(DIR.resolve("journal.tsv")) + "\n", "UNKNOWN_ROUTE");
        changed("events.log", Files.readString(DIR.resolve("events.log")) + "2026-12-26T00:00:00Z confirmed 3.5.1\n", "EVENT");
        changed("saved-3.4.0-RC6/healthy", "3.5.0\n", "OLD_VERSION");
        changed("backup/mods/stale.jar", "unresolved", "BACKUP");
        changed("stage/mods/new.jar", "unresolved", "STAGE");
        changed("stage/mods/motiquies-menus-0.2.11.jar", "bad", "SIZE");
        changed("engine.bin", "broken", "DIGEST");
        Files.writeString(DIR.resolve("current"), "4.0.0\n");
        String old = current;
        current = "4.0.0\n";
        blocked(run(), "CURRENT");
        current = old;
        Files.writeString(DIR.resolve("current"), current);
        Path coreJar = ROOT.resolve("mods/motiquies-menus-0.2.11.jar");
        Path aside = ROOT.resolve("reviewed-menu.tmp");
        Files.move(coreJar, aside);
        blocked(run(), "IO");
        byte[] changed = Files.readAllBytes(aside);
        changed[changed.length / 2] ^= 1;
        Files.write(coreJar, changed, StandardOpenOption.CREATE_NEW);
        blocked(run(), "DIGEST");
        Files.delete(coreJar);
        Files.move(aside, coreJar);
        try (var channel = FileChannel.open(DIR.resolve("lock"), WRITE); var lock = channel.lock()) {
            blocked(run(), "BUSY");
        }
        // A concurrent user choice must win even if the read-only verification has already run.
        int[] checks = {0};
        String race = ManualInstall.reconcile(ROOT, core, () -> {
            try {
                if (++checks[0] == 2) Files.writeString(FLAG, "off\n");
            } catch (IOException ex) { throw new IllegalStateException(ex); }
            return true;
        });
        blocked(race, "DISABLED");
        check(Files.readString(FLAG).equals("off\n"), "User decision changed");
        Files.writeString(FLAG, "on\n");
    }
    public static void main(String[] args) throws Exception {
        check(Files.readString(ROOT.resolve("qa-only")).equals("mqs-offline-352"), "Not a QA instance");
        current = Files.readString(DIR.resolve("current"));
        core = new LinkedHashMap<>(ManualInstall.core());
        if (args[0].startsWith("refuse-")) {
            var result = run();
            blocked(result, args[0].substring(7));
            System.out.println("RETAINED " + result);
            return;
        }
        if (args[0].equals("blocked")) {
            blocked(run(), "UNKNOWN_ROUTE");
            System.out.println("existing target retained");
            return;
        }
        if (args[0].equals("thorough")) negative();
        String result = run();
        check("RECOVERED".equals(result), "Recovery failed: " + result);
        check(!Files.exists(DIR.resolve("hold")), "Old protection remains");
        check((ManualInstall.VERSION + "\n").equals(Files.readString(DIR.resolve("current"))), "Wrong version");
        check("NO_EVIDENCE".equals(run()), "Repeated repair");
        try (var files = Files.list(DIR)) {
            List<Path> records = files.filter(p -> p.getFileName().toString().startsWith("manual-recovery-")
                    && Files.exists(p.resolve("hold"))).toList();
            check(records.size() == 1 && Files.readString(records.getFirst().resolve("current.before")).equals(current)
                    && Files.exists(records.getFirst().resolve("journal.tsv"))
                    && Files.readString(records.getFirst().resolve("proof.txt")).contains("installed="+ManualInstall.VERSION),
                    "Incomplete audit record");
        }
        System.out.println("RECOVERED " + ManualInstall.VERSION + " rejected=" + rejected);
    }
}
