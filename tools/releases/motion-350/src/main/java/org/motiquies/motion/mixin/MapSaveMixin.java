package org.motiquies.motion.mixin;

import org.motiquies.motion.Options;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(targets = "org.motiquies.client.LocalMapObservations", remap = false)
abstract class MapSaveMixin {
    @Inject(method = "splitSaves", at = @At("HEAD"), cancellable = true, require = 0)
    private static void motiquies$smallReads(CallbackInfoReturnable<Boolean> ci) {
        if (Options.MEASURE) Options.saves++;
        ci.setReturnValue(Options.map);
    }

    @Inject(method = "savePaused", at = @At("HEAD"), require = 0)
    private static void motiquies$countBatches(CallbackInfo ci) {
        if (Options.MEASURE) Options.split++;
    }
}
