package org.motiquies.menus.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.resources.ResourceLocation;
import org.motiquies.menus.MenuTheme;
import org.motiquies.menus.VoiceSurface;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.Redirect;

/** 2.6.21 draws a slider background, the live level, then an optional threshold handle and label. */
@Pseudo
@Mixin(targets = "de.maxhenkel.voicechat.gui.widgets.VoiceActivationSlider", remap = false)
abstract class VoiceMeterMixin {
    // Replace only the first (track) sprite. The mod still supplies the actual levels,
    // smoothing, blit width, scissor, threshold sprite, focus and input behaviour.
    @Redirect(method = "renderWidget", at = @At(value = "INVOKE", ordinal = 0, target =
        "Lnet/minecraft/client/gui/GuiGraphics;blitSprite(Lnet/minecraft/resources/ResourceLocation;IIII)V"),
        require = 0)
    private void motiquies$meterPlate(GuiGraphics graphics, ResourceLocation sprite,
                                      int x, int y, int width, int height) {
        if (Minecraft.getInstance().screen instanceof VoiceSurface) {
            VoiceSurface.meter(graphics, (AbstractWidget) (Object) this, x, y, width, height);
        } else {
            graphics.blitSprite(sprite, x, y, width, height);
        }
    }

    @ModifyArg(method = "renderWidget", at = @At(value = "INVOKE", target =
        "Lde/maxhenkel/voicechat/gui/widgets/VoiceActivationSlider;renderScrollingString(Lnet/minecraft/client/gui/GuiGraphics;Lnet/minecraft/client/gui/Font;II)V"),
        index = 3, require = 0)
    private int motiquies$meterText(int original) {
        return Minecraft.getInstance().screen instanceof VoiceSurface ? MenuTheme.textColor() : original;
    }
}
