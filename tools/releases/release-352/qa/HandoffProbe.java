package org.motiquies.menus;

import java.io.IOException;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HexFormat;

/** Test only. The classpath includes the menu, never the bootstrap being replaced. */
public final class HandoffProbe {
    private static void check(boolean result, String error) {
        if (!result) throw new AssertionError(error);
    }

    private static String sha(byte[] data) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(data));
    }

    public static void main(String[] args) throws Exception {
        var root = Path.of(".").toRealPath();
        check(Files.readString(root.resolve("qa-only")).equals("mqs-offline-352"), "Not an isolation fixture");
        var dir = root.resolve(".motiquies-update");
        var target = root.resolve("mods/motiquies-updater.jar");
        var old = Files.readAllBytes(target);
        var backup = dir.resolve("updater-before-" + sha(old) + ".jar.bak");
        var option = root.resolve("config/motiquies-auto-update.txt");
        var worker = dir.resolve("bootstrap-migration-worker-352.jar");
        switch (args[0]) {
            case "blocked" -> {
                boolean hadBackup = Files.exists(backup);
                check(!UpdaterBootstrapMigration.replace(root), "Refused state overwrote loader");
                check(Arrays.equals(old, Files.readAllBytes(target)), "Loader changed");
                check(Files.exists(backup) == hadBackup, "Unexpected backup");
                System.out.println("blocked");
            }
            case "bad-backup" -> {
                Files.writeString(backup, "unrecognized backup", StandardOpenOption.CREATE_NEW);
                try {
                    UpdaterBootstrapMigration.replace(root);
                    throw new AssertionError("Accepted invalid backup");
                } catch (IOException expected) {
                    check("Updater backup validation failed".equals(expected.getMessage()), "Unexpected exception");
                }
                check(Arrays.equals(old, Files.readAllBytes(target)), "Loader changed");
                check("unrecognized backup".equals(Files.readString(backup)), "Invalid backup overwritten");
                System.out.println("backup refused");
            }
            case "custom" -> {
                byte[] custom = old.clone();
                custom[custom.length - 1] ^= 1;
                Files.write(target, custom);
                check(!UpdaterBootstrapMigration.replace(root), "Changed custom updater");
                check(Arrays.equals(custom, Files.readAllBytes(target)), "Custom updater bytes lost");
                check(!Files.exists(dir.resolve("updater-before-" + sha(custom) + ".jar.bak")),
                        "Backed up unsupported updater");
                System.out.println("custom retained");
            }
            case "direct" -> {
                check(UpdaterBootstrapMigration.replace(root), "Replacement unexpectedly blocked");
                check(!UpdaterBootstrapMigration.replace(root), "Repeat replacement");
                check(Arrays.equals(old, Files.readAllBytes(backup)), "Lost old updater");
                System.out.println("direct complete");
            }
            case "non-windows" -> {
                System.setProperty("os.name", "Linux");
                UpdaterBootstrapMigration.schedule(root);
                UpdaterBootstrapMigration.schedule(root);
                System.out.println("inline shutdown scheduled");
            }
            case "windows", "bad-worker", "disable-after-schedule", "hold-after-schedule" -> {
                check(System.getProperty("os.name").startsWith("Windows"), "Requires the Windows JDK");
                if (args[0].equals("bad-worker"))
                    Files.writeString(worker, "not an executable", StandardOpenOption.CREATE_NEW);
                UpdaterBootstrapMigration.schedule(root);
                UpdaterBootstrapMigration.schedule(root);
                if (args[0].equals("disable-after-schedule")) Files.writeString(option, "off\n");
                if (args[0].equals("hold-after-schedule"))
                    Files.writeString(dir.resolve("hold"), "", StandardOpenOption.CREATE_NEW);
                check(!Files.exists(backup) && Arrays.equals(old, Files.readAllBytes(target)),
                        "Replaced while the parent still runs");
                System.out.println("windows shutdown scheduled");
            }
            default -> throw new AssertionError("Unknown case");
        }
    }
}
