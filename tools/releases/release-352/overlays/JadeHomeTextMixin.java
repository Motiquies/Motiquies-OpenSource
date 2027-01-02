package org.motiquies.menus.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Jade 15.10.6 assumes a dark panorama. Only recolour the two headings on our menu background. */
@Pseudo
@Mixin(targets = "snownee.jade.gui.HomeConfigScreen", remap = false)
abstract class JadeHomeTextMixin {
    @Redirect(method = { "render", "drawFancyTitle" }, at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Ljava/lang/String;III)I"),
        require = 0)
    private int motiquies$jadeHeading(GuiGraphics graphics, Font font, String label,
                                       int x, int y, int color) {
        if (Minecraft.getInstance().level != null) return graphics.drawString(font, label, x, y, color);
        // Jade's English subtitle embeds explicit white emphasis. Override just that
        // formatting code on pale paper. It otherwise takes precedence over the ink.
        if (MenuTheme.usesLightPalette()) label = label.replace("\u00a7f", "\u00a78");
        // Keep Jade's fade, glint, and animated position, but remove the dark drop shadow.
        int ink = (color & 0xFFFFFF) == 0xFFFFFF ? MenuTheme.textColor() : MenuTheme.mutedColor();
        return graphics.drawString(font, label, x, y, (color & 0xFF000000) | (ink & 0xFFFFFF), false);
    }
}
