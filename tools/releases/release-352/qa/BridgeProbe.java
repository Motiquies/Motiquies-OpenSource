package org.motiquies.update;

import java.nio.file.*;
import java.util.ArrayList;

/** Test the shipped 3.4.5-only prefetch logic separately from the menu that originally invoked it. */
public final class BridgeProbe {
    public static void main(String[] args) throws Exception {
        Path game = Path.of(".").toRealPath();
        if (!"mqs-offline-352".equals(Files.readString(game.resolve("qa-only"))))
            throw new IllegalArgumentException("Expected isolated fixture");
        qa.Isolated.setup(args[0], args[1]);
        var states = new ArrayList<String>();
        Prefetch.prepare(game, states::add);
        System.out.println("prefetch-status " + states.getLast());
    }
}
