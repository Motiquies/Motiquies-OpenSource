package org.motiquies.menus;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;

/** Every required core mod must participate in the receipt for this exact target. */
public final class ReceiptProbe {
    public static void main(String[] args) throws Exception {
        Path root = Path.of(".").toRealPath();
        if (!"mqs-offline-352".equals(Files.readString(root.resolve("qa-only"))))
            throw new IllegalArgumentException("Not QA");
        var dir = root.resolve(".motiquies-update");
        var core = new HashMap<String, String>();
        for (String row : Files.readAllLines(Path.of(args[0]))) {
            String[] fields = row.split("\t");
            core.put(fields[0], fields[1]);
        }
        if (core.size() != 27 || !"3.5.2".equals(PackUpdate.LOCAL) ||
                !PackUpdate.LOCAL.equals(PackUpdate.CHANNEL))
            throw new AssertionError("Version or core mismatch");
        for (var name : core.keySet()) {
            for (String replacement : new String[] {null, "0.0.0-mismatch"}) {
                var partial = new HashMap<>(core);
                partial.put(name, replacement);
                if (UpdateConfirmation.confirm(dir, partial::get) || Files.exists(dir.resolve("healthy")))
                    throw new AssertionError("Accepted incomplete core " + name);
            }
        }
        if (!UpdateConfirmation.confirm(dir, core::get))
            throw new AssertionError("Refused complete core");
        System.out.println("27 current / 27 missing / 27 mismatched");
    }
}
