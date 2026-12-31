package org.motiquies.retry.mixin;

import org.motiquies.retry.Checkpoints;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** 3.4.5-only callback. Neither cancels nor modifies the bridge worker. */
@Pseudo
@Mixin(targets="org.motiquies.menus.BridgeProgress",remap=false)
abstract class BridgeWatch {
    @Inject(method="set(Ljava/lang/String;)V",at=@At("RETURN"),require=0)
    private static void motiquiesRetry$transition(String state,CallbackInfo ci) {
        Checkpoints.bridge(state);
    }
}
