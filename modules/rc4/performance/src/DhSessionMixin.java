package org.motiquies.mobilelite.mixin;
import org.motiquies.mobilelite.MobileLite;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Pseudo
@Mixin(targets="com.seibel.distanthorizons.core.api.internal.ClientApi",remap=false)
abstract class DhSessionMixin {
    @Inject(method="onClientOnlyConnected()V",at=@At("HEAD"),cancellable=true,require=1,remap=false)
    private void motiquies$checkRemote(CallbackInfo cb){
        if(MobileLite.beginDhSession())cb.cancel();
    }

    // Keep DH cleanup, including its waiting-chunk map, even if no world was opened.
    @Inject(method="onClientOnlyDisconnected()V",at=@At("RETURN"),require=1,remap=false)
    private void motiquies$clearRemote(CallbackInfo cb){MobileLite.endDhSession();}
}
