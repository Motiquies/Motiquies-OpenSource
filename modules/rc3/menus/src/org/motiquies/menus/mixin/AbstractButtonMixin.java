package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.components.AbstractWidget;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(AbstractButton.class)
abstract class AbstractButtonMixin {
    @Inject(method = "renderWidget", at = @At("HEAD"), cancellable = true)
    private void motiquies$drawMenuButtons(GuiGraphics graphics, int mouseX, int mouseY,
                                         float partialTick, CallbackInfo info) {
        if (MenuTheme.drawButton(graphics, (AbstractWidget) (Object) this, mouseX, mouseY)) {
            info.cancel();
        }
    }
}
