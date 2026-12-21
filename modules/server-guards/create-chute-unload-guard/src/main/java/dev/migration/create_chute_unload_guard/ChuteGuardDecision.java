package dev.migration.create_chute_unload_guard;

public final class ChuteGuardDecision {
    private ChuteGuardDecision() {
    }

    public static boolean shouldRemove(boolean hasLevel, boolean chuteAtPosition) {
        return !hasLevel || !chuteAtPosition;
    }
}

/*
 * Motiquies Open Source component source: modules/server-guards/create-chute-unload-guard
 * Purpose, provenance and license terms: see modules/server-guards/create-chute-unload-guard/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
