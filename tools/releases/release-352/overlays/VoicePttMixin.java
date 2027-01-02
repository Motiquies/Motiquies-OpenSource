package org.motiquies.menus.mixin;

import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Pseudo
@Mixin(targets = "de.maxhenkel.voicechat.gui.onboarding.PttOnboardingScreen", remap = false)
abstract class VoicePttMixin {
    // This step draws one extra description beside the original rebind button.
    @ModifyArg(method = "renderBackground", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/util/FormattedCharSequence;IIIZ)I"),
        index = 4)
    private int motiquies$pttHint(int color) {
        return MenuTheme.controlColor();
    }
}
