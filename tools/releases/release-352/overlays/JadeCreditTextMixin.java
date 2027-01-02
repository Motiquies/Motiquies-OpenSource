package org.motiquies.menus.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Preserve the original clickable author credit and translation, including its opacity. */
@Pseudo
@Mixin(targets = "snownee.jade.gui.CreditButton", remap = false)
abstract class JadeCreditTextMixin {
    @Redirect(method = "renderWidget", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/network/chat/Component;III)I"),
        require = 0)
    private int motiquies$jadeCredit(GuiGraphics graphics, Font font, Component label,
                                      int x, int y, int color) {
        if (Minecraft.getInstance().level != null) return graphics.drawString(font, label, x, y, color);
        int tone = (color & 0xFF000000) | (MenuTheme.controlColor() & 0xFFFFFF);
        return graphics.drawString(font, label, x, y, tone, false);
    }
}
