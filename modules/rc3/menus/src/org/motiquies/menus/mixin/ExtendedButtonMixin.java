package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.neoforged.neoforge.client.gui.widget.ExtendedButton;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ExtendedButton.class)
abstract class ExtendedButtonMixin {
    @Inject(method = "renderWidget", at = @At("HEAD"), cancellable = true)
    private void motiquies$drawGlassButton(GuiGraphics graphics, int mouseX, int mouseY, float tick, CallbackInfo info) {
        if (MenuTheme.drawButton(graphics, (ExtendedButton) (Object) this, mouseX, mouseY)) info.cancel();
    }
}
