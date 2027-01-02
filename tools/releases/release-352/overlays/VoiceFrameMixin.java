package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import org.motiquies.menus.VoiceSurface;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Pseudo
@Mixin(targets = "de.maxhenkel.voicechat.gui.VoiceChatScreenBase", remap = false)
abstract class VoiceFrameMixin implements VoiceSurface.Frame {
    @Shadow protected int guiLeft;
    @Shadow protected int guiTop;
    @Shadow protected int xSize;
    @Shadow protected int ySize;
    @Unique private boolean motiquies$voiceFrameDrawn;

    // In 2.6.21 the base calls renderBackground directly, then again through Screen.render.
    // Composite the translucent panel just once without replacing either render method.
    @Inject(method = "render(Lnet/minecraft/client/gui/GuiGraphics;IIF)V", at = @At("HEAD"))
    private void motiquies$beginVoiceFrame(CallbackInfo info) {
        motiquies$voiceFrameDrawn = false;
    }

    @Override
    public void motiquies$drawVoiceFrame(GuiGraphics graphics, int mouseX, int mouseY) {
        if (motiquies$voiceFrameDrawn) return;
        motiquies$voiceFrameDrawn = true;
        VoiceSurface.panel((Screen) (Object) this, graphics, mouseX, mouseY,
            guiLeft, guiTop, xSize, ySize, false);
    }
}
