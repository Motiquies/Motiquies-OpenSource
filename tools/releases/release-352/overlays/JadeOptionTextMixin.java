package org.motiquies.menus.mixin;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Keep long translated labels clear of Jade's right-hand widgets on compact screens. */
@Pseudo
@Mixin(targets = "snownee.jade.gui.config.value.OptionValue", remap = false)
abstract class JadeOptionTextMixin {
    @Shadow public boolean serverFeature;

    @Redirect(method = "render", at = @At(value = "INVOKE", ordinal = 0, target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/network/chat/Component;III)I"),
        require = 0)
    private int motiquies$jadeOptionText(GuiGraphics graphics, Font font, Component label, int x, int y, int ink,
                                         GuiGraphics page, int index, int top, int left, int width, int height,
                                         int mouseX, int mouseY, boolean hover, float tick) {
        // 15.10.6 OptionsList.Entry anchors the first widget 110 pixels from the right.
        int available = Math.max(1, left + width - 110 - 3 - x - (serverFeature ? 8 : 0));
        int raw = font.width(label);
        if (raw <= available) return graphics.drawString(font, label, x, y, ink);

        // Use a second line where necessary. Scale within the existing row; no button,
        // scrolling, narration or hover coordinates change.
        int wrap = Math.max(available, (raw + 1) / 2);
        var lines = font.split(label, wrap);
        if (lines.size() > 2) lines = font.split(label, Math.max(wrap, raw * 2 / 3));
        int longest = 1;
        for (var line : lines) longest = Math.max(longest, font.width(line));
        int block = Math.max(1, lines.size() * font.lineHeight);
        float scale = Math.min(1f, Math.min(available / (float) longest, (height - 1f) / block));
        var pose = graphics.pose();
        pose.pushPose();
        try {
            pose.translate(x, top + (height - block * scale) / 2f, 0);
            pose.scale(scale, scale, 1);
            for (int i = 0; i < lines.size(); ++i) {
                graphics.drawString(font, lines.get(i), 0, i * font.lineHeight, ink, false);
            }
        } finally {
            pose.popPose();
        }
        return x + Math.round(longest * scale);
    }

    @Redirect(method = "render", at = @At(value = "INVOKE", ordinal = 1, target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/network/chat/Component;III)I"),
        require = 0)
    private int motiquies$jadeServerFlag(GuiGraphics graphics, Font font, Component label, int x, int y, int ink,
                                         GuiGraphics page, int index, int top, int left, int width, int height,
                                         int mouseX, int mouseY, boolean hover, float tick) {
        int edge = left + width - 110 - 3;
        return graphics.drawString(font, label, Math.min(x, edge - font.width(label)), y, ink);
    }
}
