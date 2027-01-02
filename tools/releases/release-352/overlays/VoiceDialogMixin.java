package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import org.motiquies.menus.MenuTheme;
import org.motiquies.menus.VoiceSurface;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Only these 2.6.21 implementations use renderBackground solely for their panel texture. */
@Pseudo
@Mixin(targets = {
    "de.maxhenkel.voicechat.gui.VoiceChatScreen",
    "de.maxhenkel.voicechat.gui.VoiceChatSettingsScreen",
    "de.maxhenkel.voicechat.gui.CreateGroupScreen",
    "de.maxhenkel.voicechat.gui.EnterPasswordScreen",
    "de.maxhenkel.voicechat.gui.audiodevice.SelectDeviceScreen",
    "de.maxhenkel.voicechat.gui.group.GroupScreen",
    "de.maxhenkel.voicechat.gui.group.JoinGroupScreen",
    "de.maxhenkel.voicechat.gui.volume.AdjustVolumesScreen"
}, remap = false)
abstract class VoiceDialogMixin implements VoiceSurface {
    @Inject(method = "renderBackground(Lnet/minecraft/client/gui/GuiGraphics;IIF)V",
        at = @At("HEAD"), cancellable = true)
    private void motiquies$voiceDialog(GuiGraphics graphics, int mouseX, int mouseY,
                                       float tick, CallbackInfo info) {
        if ((Object) this instanceof VoiceSurface.Frame frame) {
            frame.motiquies$drawVoiceFrame(graphics, mouseX, mouseY);
            info.cancel();
        }
    }

    // Titles use either Component or FormattedCharSequence. Change their colour at
    // the specific call sites, leaving live device rows, recording indicators and HUD alone.
    @ModifyArg(method = "renderForeground", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/network/chat/Component;IIIZ)I"),
        index = 4, require = 0)
    private int motiquies$voiceLabel(int color) {
        int rgb = color & 0xffffff;
        return rgb == 0x404040 || rgb == 0xffffff ? MenuTheme.textColor() : color;
    }

    @ModifyArg(method = "renderForeground", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/util/FormattedCharSequence;IIIZ)I"),
        index = 4, require = 0)
    private int motiquies$voiceTitle(int color) {
        return MenuTheme.textColor();
    }

    @ModifyArg(method = "renderForeground", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawCenteredString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/network/chat/Component;III)V"),
        index = 4, require = 0)
    private int motiquies$emptyVoiceList(int color) {
        return MenuTheme.mutedColor();
    }
}
