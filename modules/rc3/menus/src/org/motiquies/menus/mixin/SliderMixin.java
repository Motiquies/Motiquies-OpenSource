package org.motiquies.menus.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractSliderButton;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.network.chat.Component;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(AbstractSliderButton.class)
abstract class SliderMixin extends AbstractWidget {
    @Shadow protected double value;

    protected SliderMixin(int x, int y, int width, int height, Component message) {
        super(x, y, width, height, message);
    }

    @Inject(method = "renderWidget", at = @At("HEAD"), cancellable = true)
    private void motiquies$glassSlider(GuiGraphics graphics, int mouseX, int mouseY, float tick, CallbackInfo info) {
        var game = Minecraft.getInstance();
        if (game.screen == null || getWidth() < 14 || getHeight() < 16) return;
        info.cancel();
        if (alpha <= .015f) return;
        MenuTheme.drawSlider(graphics, this, mouseX, value, alpha);
        int color = (active ? MenuTheme.controlColor() : MenuTheme.mutedColor()) & 0x00ffffff;
        color |= Math.max(4, Math.round(alpha * 255)) << 24;
        int labelWidth = game.font.width(getMessage());
        if (labelWidth <= getWidth() - 8) {
            graphics.drawString(game.font, getMessage(), getX() + (getWidth() - labelWidth) / 2,
                getY() + (getHeight() - game.font.lineHeight - 4) / 2, color, false);
        } else {
            renderScrollingString(graphics, game.font, getMessage(), getX() + 4, getY() + 1,
                getRight() - 4, getBottom() - 5, color);
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
