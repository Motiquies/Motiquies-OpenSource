package org.motiquies.retry;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.multiplayer.JoinMultiplayerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.neoforged.neoforge.client.event.ScreenEvent;

/** Relabel only the address action without replacing the widget or changing focus order. */
final class AddressLabel {
    private AddressLabel() {}

    static void apply(ScreenEvent.Init.Post event) {
        if (!(event.getScreen() instanceof JoinMultiplayerScreen)) return;
        String lang = Minecraft.getInstance().getLanguageManager().getSelected();
        if (!"zh_cn".equals(lang) && !"en_us".equals(lang)) return;
        for (var child : event.getListenersList()) {
            if (!(child instanceof Button button)
                    || !(button.getMessage().getContents() instanceof TranslatableContents text)) continue;
            if (!"selectServer.direct".equals(text.getKey())
                    && !"screen.motiquies_menus.manual_address".equals(text.getKey())
                    && !"motiquies_retry.address".equals(text.getKey())) continue;
            // Leave the original button, keyboard position and press callback alone.
            // The vanilla translation handles both screen titles and normal buttons.
            // Older preview/resource packs may still have their own label.
            String label = "zh_cn".equals(lang) ? "直接输入地址" : "Enter Server Address";
            if (!label.equals(button.getMessage().getString())) {
                button.setMessage(Component.translatableWithFallback("motiquies_retry.address", label));
            }
            button.setTooltip(Tooltip.create(Component.literal("zh_cn".equals(lang)
                ? "进本服请先选一条线路，再点「加入服务器」。有其他服务器地址时才用这里。"
                : "To join Motiquies, select a route and click Join Server. Use this button to type an address.")));
        }
    }
}
