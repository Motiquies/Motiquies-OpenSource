package dev.migration.create_chute_unload_guard;

public final class ChuteGuardDecision {
    private ChuteGuardDecision() {
    }

    public static boolean shouldRemove(boolean hasLevel, boolean chuteAtPosition) {
        return !hasLevel || !chuteAtPosition;
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/create-chute-unload-guard--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/create-chute-unload-guard--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
