package org.motiquies.menus.mixin;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

@Mixin(GuiGraphics.class)
abstract class TitleFooterTextMixin {
    @ModifyVariable(method = "drawString(Lnet/minecraft/client/gui/Font;Ljava/lang/String;IIIZ)I",
        at = @At("HEAD"), argsOnly = true, ordinal = 2)
    private int motiquies$versionInk(int color, Font font, String text, int x, int y, int original, boolean shadow) {
        return MenuTheme.footerColor(y, color);
    }

    @ModifyVariable(method = "drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/network/chat/Component;IIIZ)I",
        at = @At("HEAD"), argsOnly = true, ordinal = 2)
    private int motiquies$copyrightInk(int color, Font font, Component text, int x, int y, int original, boolean shadow) {
        return MenuTheme.footerColor(y, color);
    }

    @ModifyVariable(method = "drawString(Lnet/minecraft/client/gui/Font;Ljava/lang/String;IIIZ)I",
        at = @At("HEAD"), argsOnly = true, ordinal = 0)
    private boolean motiquies$versionShadow(boolean shadow, Font font, String text, int x, int y, int color,
                                           boolean original) {
        return shadow && !MenuTheme.usesDefaultInk(y) && !MenuTheme.usesWebsiteControls();
    }

    @ModifyVariable(method = "drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/util/FormattedCharSequence;IIIZ)I",
        at = @At("HEAD"), argsOnly = true, ordinal = 0)
    private boolean motiquies$copyrightShadow(boolean shadow, Font font, FormattedCharSequence text, int x, int y,
                                             int color, boolean original) {
        return shadow && !MenuTheme.usesDefaultInk(y) && !MenuTheme.usesWebsiteControls();
    }

    @ModifyVariable(method = "drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/util/FormattedCharSequence;IIIZ)I",
        at = @At("HEAD"), argsOnly = true, ordinal = 2)
    private int motiquies$defaultPageInk(int color, Font font, FormattedCharSequence text, int x, int y,
                                        int original, boolean shadow) {
        return MenuTheme.footerColor(y, color);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
