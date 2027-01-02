package org.motiquies.update;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/**
 * Local unit harness, never a launch entrypoint or an update server.
 * The package-private transaction classes are the ones from the release JAR.
 * The draft test plan is never installed as a trusted index.
 */
public final class OfflineTransaction {
    private static final String ENGINE = "f13281c5853b42a5c8666f879b18672959384051d6ce1e813704629c5350b6e8";

    private static void require(boolean test, String reason) {
        if (!test) throw new AssertionError(reason);
    }

    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]).toRealPath();
        Path feed = Path.of(args[1]).toRealPath();
        String mode = args[2];
        require(root.equals(Path.of(".").toRealPath()) && Files.isRegularFile(root.resolve("qa-only"))
                && Files.readString(root.resolve("qa-only")).equals("mqs-offline-352")
                && feed.getParent().equals(root.getParent()), "isolated fixture required");
        require(Set.of("ok", "badrange", "mirror", "timeout", "offline", "extra", "modified",
                "disabled", "tampered", "config").contains(mode), "unknown scenario");
        qa.Isolated.setup(feed.toString(), mode);
        var dir = root.resolve(".motiquies-update");
        var draft = feed.resolve("3.5.1.unsigned");
        var lines = Files.readAllLines(draft);
        // Verify the normal entry point does reject this unsigned artifact.
        try {
            Boot.verify(Files.readAllBytes(draft), "3.5.1");
            throw new AssertionError("unsigned file accepted");
        } catch (IOException expected) {
            require("signature size".equals(expected.getMessage()), "signature check did not run");
        }
        require("3.5.1".equals(Boot.read(dir.resolve("current"))) && !Files.exists(dir.resolve("pending"))
                && !Files.exists(dir.resolve("hold")) && UpdatePreference.enabled(root), "unexpected local state");
        require(lines.getFirst().equals("MQ1\t3.5.1\t3.5.2\t1.21.1/21.1.248\tSTART\tEND\t" + ENGINE),
                "not the reviewed candidate contract");
        if (Files.exists(dir.resolve("committed"))) Boot.cleanState(dir, "3.5.1");
        var base = new HashMap<String, String>();
        var ids = new HashSet<String>();
        var changes = new ArrayList<String>();
        long bytes = 0;
        for (String line : lines.subList(1, lines.size())) {
            String[] row = line.split("\t", -1);
            switch (row[0]) {
                case "id" -> require(row.length == 2 && ids.add(row[1]), "id");
                case "base" -> require(row.length == 3 && base.put(row[1], row[2]) == null, "base");
                default -> {
                    require(row.length == 7 && (row[0].equals("kubejs/config/client.json") ||
                            row[0].equals("mods/jadeliquid-0.1.0-mqs352.jar") ||
                            row[0].matches("mods/motiquies-[a-zA-Z0-9_.+-]+\\.jar"))
                            && !row[0].equalsIgnoreCase("mods/motiquies-updater.jar"), "bad plan row");
                    long size = Long.parseLong(row[5]);
                    require(size > 0 && size <= 67108864L, "size");
                    bytes += size;
                    changes.add(line);
                }
            }
        }
        require(!ids.isEmpty() && base.size() == 312 && !changes.isEmpty() &&
                bytes <= 180000000L && changes.size() <= 128, "plan budget");
        Guards.ID = ids;
        var expected = switch (mode) {
            case "badrange" -> "unexpected download data";
            case "timeout" -> "timeout";
            case "offline" -> "forced offline";
            case "extra" -> "overlapping ID";
            case "modified" -> "preexisting change";
            case "disabled" -> "user disabled";
            case "config" -> "unsafe config";
            default -> "";
        };
        List<String[]> rows;
        try {
            rows = Guards.prepare(root, changes, base);
            require(!rows.isEmpty(), "empty transaction");
            Fetch.stage(root, rows, "3.5.2");
            Guards.finish(root, rows, "3.5.1", "3.5.2");
        } catch (IOException e) {
            if (expected.equals("timeout") && e instanceof java.net.SocketTimeoutException ||
                    !expected.isEmpty() && expected.equals(e.getMessage())) {
                System.out.println("blocked " + mode);
                return;
            }
            throw e;
        }
        require(expected.isEmpty(), "unexpectedly proceeded " + mode);
        if (mode.equals("tampered")) {
            Files.writeString(dir.resolve("stage").resolve(rows.getFirst()[0]), "broken");
        }
        byte[] engine = Files.readAllBytes(feed.resolve("Motiquies-engine-" + ENGINE + ".bin"));
        require(Boot.hash(engine).equals(ENGINE), "changed engine");
        var module = new Boot.Module().engine(engine);
        require("MQ1".equals(module.getMethod("slot").invoke(null)), "ABI");
        Object result = module.getMethod("apply", Path.class, List.class, String.class)
                              .invoke(null, root, rows, "3.5.2");
        if (mode.equals("tampered")) {
            require("A corrupt".equals(result), "altered stage not rejected");
            System.out.println("blocked " + mode);
            return;
        }
        require("MQ1 applied".equals(result), "unexpected transaction " + result);
        Boot.clear(dir);
        Boot.log(dir, "3.5.1 -> 3.5.2 " + result);
    }
}
