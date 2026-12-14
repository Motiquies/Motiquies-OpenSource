package org.motiquies.menus.mixin;

import net.minecraft.client.gui.components.FocusableTextWidget;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(FocusableTextWidget.class)
abstract class FocusableTextWidgetMixin {
    @ModifyArg(method = "renderWidget", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;fill(IIIII)V"), index = 4)
    private int motiquies$panelColor(int original) {
        return MenuTheme.usesWebsiteControls() ? MenuTheme.selectionColor() : original;
    }

    @ModifyArg(method = "renderWidget", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;renderOutline(IIIII)V"), index = 4)
    private int motiquies$focusOutline(int original) {
        if (!MenuTheme.usesWebsiteControls()) return original;
        var text = (FocusableTextWidget) (Object) this;
        return text.isFocused() ? MenuTheme.controlColor() : MenuTheme.lineColor();
    }
}
