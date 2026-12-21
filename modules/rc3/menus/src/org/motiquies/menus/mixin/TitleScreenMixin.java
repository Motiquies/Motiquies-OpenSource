package org.motiquies.menus.mixin;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.LogoRenderer;
import net.minecraft.client.gui.components.SplashRenderer;
import net.minecraft.client.gui.screens.TitleScreen;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(TitleScreen.class)
abstract class TitleScreenMixin {
    @Inject(method = "renderPanorama", at = @At("HEAD"), cancellable = true)
    private void motiquies$drawTitleArtwork(GuiGraphics graphics, float partialTick, CallbackInfo info) {
        TitleScreen screen = (TitleScreen) (Object) this;
        if (MenuTheme.active(screen)) {
            MenuTheme.drawTitle(graphics, screen);
            info.cancel();
        }
    }

    @Redirect(method = "render", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/client/gui/components/LogoRenderer;renderLogo(Lnet/minecraft/client/gui/GuiGraphics;IF)V"))
    private void motiquies$drawNoVanillaLogo(LogoRenderer renderer, GuiGraphics graphics, int width, float opacity) {
        if (!MenuTheme.active((TitleScreen) (Object) this)) renderer.renderLogo(graphics, width, opacity);
    }

    @Redirect(method = "render", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/client/gui/components/SplashRenderer;render(Lnet/minecraft/client/gui/GuiGraphics;ILnet/minecraft/client/gui/Font;I)V"))
    private void motiquies$drawNoVanillaSplash(SplashRenderer renderer, GuiGraphics graphics, int width, Font font, int color) {
        if (!MenuTheme.active((TitleScreen) (Object) this)) renderer.render(graphics, width, font, color);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
