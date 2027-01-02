package lab352.mixin;

import java.io.IOException;
import net.minecraft.client.gui.screens.multiplayer.JoinMultiplayerScreen;
import net.minecraft.client.multiplayer.ServerStatusPinger;
import net.minecraft.client.server.LanServerDetection;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Only loaded in the isolated, offline QA instance, never included in the menu.
@Mixin(JoinMultiplayerScreen.class)
abstract class NoDiscovery {
    @Redirect(method = "init", at = @At(value = "NEW", target =
        "net/minecraft/client/server/LanServerDetection$LanServerDetector"))
    private LanServerDetection.LanServerDetector lab$offline(LanServerDetection.LanServerList list)
            throws IOException {
        throw new IOException("LAN discovery intentionally disabled by local UI QA");
    }
}

@Mixin(ServerStatusPinger.class)
abstract class NoPing {
    @Inject(method = "pingServer", at = @At("HEAD"), cancellable = true)
    private void lab$noPing(CallbackInfo info) { info.cancel(); }
}

@Mixin(targets = {
    "de.maxhenkel.voicechat.voice.client.microphone.ALMicrophone",
    "de.maxhenkel.voicechat.voice.client.microphone.JavaxMicrophone"
}, remap = false)
abstract class NoMicrophone {
    @Inject(method = "open()V", at = @At("HEAD"))
    private void lab$noCapture(CallbackInfo info) { throw new SecurityException("No microphone in UI QA"); }
}
