package org.motiquies.menus;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;

/** Standalone release QA. Never included in the game. */
public final class ApplyTest {
    public static void main(String[] args) throws Exception {
        var root = Path.of(args[0]).toRealPath();
        if (!Files.isRegularFile(root.resolve("qa-only"))) throw new IllegalStateException("Not QA");
        var mods = new HashMap<String,String>();
        for (String line : Files.readAllLines(Path.of(args[1]))) {
            var parts = line.split("\t");
            mods.put(parts[0], parts[1]);
        }
        if (args[2].equals("incomplete")) mods.remove("motiquies_nether_quality");
        if (args[2].equals("direct")) {
            System.out.println("direct=" + UpdaterBootstrapMigration.replace(root));
        } else {
            UpdaterBootstrapMigration.schedule(root);
        }
        System.out.println("confirmed=" + UpdateConfirmation.confirm(root.resolve(".motiquies-update"),mods::get));
    }
}
