package org.motiquies.menus.mixin;

import net.minecraft.client.gui.components.AbstractStringWidget;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(AbstractStringWidget.class)
abstract class AbstractStringWidgetMixin {
    @Unique private boolean motiquies$explicitColor;

    @Inject(method = "setColor", at = @At("HEAD"))
    private void motiquies$trackExplicitColor(int color, CallbackInfoReturnable<AbstractStringWidget> result) {
        motiquies$explicitColor = true;
    }

    @Inject(method = "getColor", at = @At("RETURN"), cancellable = true)
    private void motiquies$defaultLabelColor(CallbackInfoReturnable<Integer> result) {
        if (!motiquies$explicitColor && MenuTheme.usesWebsiteControls()) {
            result.setReturnValue(MenuTheme.textColor());
        }
    }
}
