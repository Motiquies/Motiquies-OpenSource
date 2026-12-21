package org.motiquies.client;

import net.minecraft.network.chat.Component;

public final class JoinChatNoticesTest {
    public static void main(String[] args) {
        var warning = Component.translatable("zstdnet.krypton_fallback");
        var declaration = Component.empty();
        for (String key : new String[] {
                "declaration.title", "declaration.line1", "declaration.link_text",
                "declaration.line1_end", "declaration.warning", "declaration.suggestion_title",
                "declaration.suggestion1", "declaration.suggestion2", "declaration.suggestion3",
                "declaration.thanks"
        }) {
            declaration.append(Component.translatable(key));
        }

        require(JoinChatNotices.shouldHide(warning), "Hide the exact ZstdNet fallback notice");
        require(JoinChatNotices.shouldHide(declaration), "Hide the complete Yuushya join declaration");
        require(!JoinChatNotices.shouldHide(warning.copy().append(" details")), "Keep augmented warnings");
        require(!JoinChatNotices.shouldHide(Component.literal("zstdnet.krypton_fallback")), "Keep literal text");
        require(!JoinChatNotices.shouldHide(Component.translatable("zstdnet.error")), "Keep other ZstdNet warnings");
        require(!JoinChatNotices.shouldHide(Component.translatable("declaration.warning")), "Keep a standalone declaration key");
        require(!JoinChatNotices.shouldHide(declaration.copy().append(" details")), "Keep other compound messages");
        require(!JoinChatNotices.shouldHide(Component.literal("[MapSyncer] Nearby map updates")), "Keep MapSyncer");
        require(!JoinChatNotices.shouldHide(Component.literal("Please register")), "Keep registration");
        require(!JoinChatNotices.shouldHide(Component.literal("Distant Horizons: Client level loading failed.")), "Keep DH");
        System.out.println("Two exact join notices are hidden; other messages pass");
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}

/*
 * Motiquies Open Source component source: modules/client-data-migration
 * Purpose, provenance and license terms: see modules/client-data-migration/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
