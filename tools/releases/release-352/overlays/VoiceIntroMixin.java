package org.motiquies.menus.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import org.motiquies.menus.MenuTheme;
import org.motiquies.menus.VoiceSurface;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Pseudo
@Mixin(targets = "de.maxhenkel.voicechat.gui.onboarding.OnboardingScreenBase", remap = false)
abstract class VoiceIntroMixin implements VoiceSurface {
    @Shadow protected int guiLeft;
    @Shadow protected int guiTop;
    @Shadow protected int contentWidth;
    @Shadow protected int contentHeight;

    // Only replace the base background. The individual steps draw their live contents
    // after calling super.renderBackground, including the input level and device list.
    @Inject(method = "renderBackground(Lnet/minecraft/client/gui/GuiGraphics;IIF)V",
        at = @At("HEAD"), cancellable = true)
    private void motiquies$voiceIntro(GuiGraphics graphics, int mouseX, int mouseY,
                                      float tick, CallbackInfo info) {
        Screen screen = (Screen) (Object) this;
        if (Minecraft.getInstance().level != null) screen.renderTransparentBackground(graphics);
        VoiceSurface.panel(screen, graphics, mouseX, mouseY,
            guiLeft, guiTop, contentWidth, contentHeight, true);
        info.cancel();
    }

    @ModifyArg(method = {"renderTitle", "renderMultilineText"}, at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/util/FormattedCharSequence;IIIZ)I"),
        index = 4)
    private int motiquies$introText(int color) {
        return MenuTheme.textColor();
    }
}
