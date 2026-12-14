package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.ReceivingLevelScreen;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ReceivingLevelScreen.class)
abstract class ReceivingLevelScreenMixin {
    @Inject(method = "renderBackground", at = @At("HEAD"), cancellable = true)
    private void motiquies$drawTerrainBackground(GuiGraphics graphics, int mouseX, int mouseY,
                                                float partialTick, CallbackInfo info) {
        MenuTheme.drawLoadingBackground(graphics, (ReceivingLevelScreen) (Object) this);
        info.cancel();
    }
}
