package org.motiquies.menus.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.options.OptionsScreen;
import net.minecraft.resources.ResourceLocation;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Only change the DH shortcut on vanilla Options. Keep the original widget and dispatch. */
@Pseudo
@Mixin(targets = "com.seibel.distanthorizons.common.wrappers.gui.TexturedButtonWidget_neoforge", remap = false)
abstract class DhOptionsIconMixin {
    @Shadow @Final private ResourceLocation textureResourceLocation;

    @Inject(method = "renderWidget", at = @At("HEAD"), cancellable = true, require = 0)
    private void motiquies$drawHorizon(GuiGraphics graphics, int mouseX, int mouseY, float delta,
                                       CallbackInfo info) {
        if (!(Minecraft.getInstance().screen instanceof OptionsScreen screen)
            || !"distanthorizons".equals(textureResourceLocation.getNamespace())
            || !"textures/gui/button.png".equals(textureResourceLocation.getPath())) return;
        Button button = (Button) (Object) this;
        if (screen.children().contains(button) && MenuTheme.drawHorizonButton(graphics, button, mouseX, mouseY))
            info.cancel();
    }
}
