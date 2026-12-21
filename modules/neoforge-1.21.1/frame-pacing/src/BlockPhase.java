package moe.motiquies.framepacing.mix;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import moe.motiquies.framepacing.Frame;
@Mixin(targets="net.caffeinemc.mods.sodium.client.render.SodiumWorldRenderer",remap=false,priority=500)
abstract class BlockPhase {
 @Inject(method="renderBlockEntities",at=@At("HEAD"),require=1,remap=false)
 private void mqIn8(CallbackInfo ci){Frame.depth++;}
 @Inject(method="renderBlockEntities",at=@At("RETURN"),require=1,remap=false)
 private void mqOut8(CallbackInfo ci){Frame.depth--;}
}
