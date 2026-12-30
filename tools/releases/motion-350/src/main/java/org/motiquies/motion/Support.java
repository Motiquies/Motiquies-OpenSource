package org.motiquies.motion;

import java.util.Map;
import java.util.function.Function;

/**
 * This preview is for one tested client generation. Ignore related mixins together
 * when an upstream implementation is missing or its version changes.
 */
public final class Support {
    static final Map<String,String> CLIENT = Map.of(
        "motiquies_client_migration", "0.3.27",
        "motiquies_frame_pacing", "0.1.5",
        "kubejs", "2101.7.2-build.368",
        "punchy", "3.2b",
        "tacz", "1.2.0-hotfix",
        "iris", "1.8.13-snapshot+mc1.21.1-local",
        "xaerominimap", "26.4.2",
        "xaeroworldmap", "1.45.0",
        "irons_spellbooks", "1.21.1-3.16.3",
        "sodium", "0.8.13-beta.2+mc1.21.1");

    static boolean supported(Function<String,String> version) {
        return CLIENT.entrySet().stream().allMatch(e -> e.getValue().equals(version.apply(e.getKey())));
    }

    private Support() {}
}
