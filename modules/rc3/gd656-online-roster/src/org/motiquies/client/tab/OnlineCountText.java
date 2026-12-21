package org.motiquies.client.tab;

import net.minecraft.network.chat.Component;

public final class OnlineCountText {
    private OnlineCountText() {}

    public static Component label(int onlinePlayers) {
        return Component.translatable("hud.motiquies_tab_count.online_players", onlinePlayers);
    }

    public static float fitScale(int textWidth, int availableWidth) {
        return Math.min(1.0f, Math.max(1, availableWidth - 2) / (float) Math.max(1, textWidth));
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/gd656-online-roster
 * Purpose, provenance and license terms: see modules/rc3/gd656-online-roster/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
