package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(AbstractWidget.class)
abstract class NativeWidgetInkMixin {
    @Inject(method = "render", at = @At("HEAD"))
    private void motiquies$enterWidget(GuiGraphics graphics, int mouseX, int mouseY, float tick, CallbackInfo info) {
        MenuTheme.beginWidget();
    }

    @Inject(method = "render", at = @At("RETURN"))
    private void motiquies$leaveWidget(GuiGraphics graphics, int mouseX, int mouseY, float tick, CallbackInfo info) {
        MenuTheme.endWidget();
    }
}
