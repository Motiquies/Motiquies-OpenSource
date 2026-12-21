package org.motiquies.mobilelite.mixin;

import org.motiquies.mobilelite.MobileLite;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** C6C checks the overworld every tick. Preserve its fog logic and all of its other settings. */
@Pseudo
@Mixin(targets="org.huahua.pr.Content.Compact.DH.DH",remap=false)
abstract class AutoDhMixin {
    @Inject(method="EnableDH()V",at=@At("HEAD"),cancellable=true,remap=false,require=1)
    private static void motiquies$keepUserChoice(CallbackInfo callback){
        if(MobileLite.smoothActive())callback.cancel();
    }
}
