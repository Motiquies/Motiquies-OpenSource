package org.motiquies.mobilelite.mixin;
import org.motiquies.mobilelite.MobileLite;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Pseudo
@Mixin(targets="com.seibel.distanthorizons.core.api.internal.SharedApi",remap=false)
abstract class DhChunkMixin {
    // Without a DH world, the ordinary update path would retain incoming chunks.
    @Inject(method="applyChunkUpdate",at=@At("HEAD"),cancellable=true,require=1,allow=1,remap=false)
    private void motiquies$skipRemoteQueue(CallbackInfo cb){
        if(MobileLite.skippingDh())cb.cancel();
    }
}
