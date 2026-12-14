package org.motiquies.androidcompat.mixin;

import net.minecraft.network.Connection;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(targets = {
        "cn.tohsaka.factory.zstdnet.network.LanCompressionSync$PrepareMessage",
        "cn.tohsaka.factory.zstdnet.network.LanCompressionSync$IntegratedPrepareMessage"
}, remap = false)
public class ZstdPrepareMixin {
    @Redirect(method = "lambda$handle$1", at = @At(value = "INVOKE", target =
            "Lcn/tohsaka/factory/zstdnet/core/transport/ZstdPipeline;installClientDecoder(Lnet/minecraft/network/Connection;Ljava/lang/Runnable;)V"),
            require = 1, allow = 1, remap = false)
    private static void motiquies$keepExistingCompression(Connection connection, Runnable afterInstall) {
        // The callback would accept the upgrade. Leave compression unchanged on both endpoints.
        System.getLogger("MotiquiesAndroidCompat").log(System.Logger.Level.INFO,
                "Skipping ZstdNet native compression upgrade on Android.");
    }
}
