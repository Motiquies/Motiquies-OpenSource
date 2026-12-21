package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.MultiLineLabel;
import net.minecraft.client.gui.screens.ConfirmScreen;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(ConfirmScreen.class)
abstract class ConfirmScreenMixin {
    @ModifyArg(method = "render", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawCenteredString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/network/chat/Component;III)V"),
        index = 4)
    private int motiquies$confirmTitleColor(int original) {
        return MenuTheme.usesWebsiteControls() ? MenuTheme.textColor() : original;
    }

    @Redirect(method = "render", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/components/MultiLineLabel;renderCentered(Lnet/minecraft/client/gui/GuiGraphics;II)V"))
    private void motiquies$confirmBodyColor(MultiLineLabel label, GuiGraphics graphics, int x, int y) {
        if (MenuTheme.usesWebsiteControls()) {
            label.renderCentered(graphics, x, y, 9, MenuTheme.textColor());
        } else {
            label.renderCentered(graphics, x, y);
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
