package org.motiquies.client;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.PlainTextContents;
import net.minecraft.network.chat.contents.TranslatableContents;

/** Matches two join notices before localization and chat layout. */
public final class JoinChatNotices {
    private static final List<String> YUUSHYA_DECLARATION = List.of(
            "declaration.title", "declaration.line1", "declaration.link_text",
            "declaration.line1_end", "declaration.warning", "declaration.suggestion_title",
            "declaration.suggestion1", "declaration.suggestion2", "declaration.suggestion3",
            "declaration.thanks");

    private JoinChatNotices() {}

    public static boolean shouldHide(Component message) {
        if (translation(message, "zstdnet.krypton_fallback")) return true;

        var parts = message.getSiblings();
        if (!PlainTextContents.EMPTY.equals(message.getContents())
                || parts.size() != YUUSHYA_DECLARATION.size()) return false;
        for (int index = 0; index < parts.size(); index++) {
            if (!translation(parts.get(index), YUUSHYA_DECLARATION.get(index))) return false;
        }
        return true;
    }

    private static boolean translation(Component component, String key) {
        return component.getContents() instanceof TranslatableContents text
                && key.equals(text.getKey())
                && text.getArgs().length == 0
                && component.getSiblings().isEmpty();
    }
}
