package moe.motiquies.framepacing.mix;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import moe.motiquies.framepacing.Frame;
@Mixin(targets="net.minecraft.client.particle.ParticleEngine",remap=false,priority=500)
abstract class ParticlePhase {
 @ModifyVariable(method="render(Lnet/minecraft/client/renderer/LightTexture;Lnet/minecraft/client/Camera;FLnet/minecraft/client/renderer/culling/Frustum;Ljava/util/function/Predicate;)V",at=@At("HEAD"),argsOnly=true,ordinal=0,require=1)
 private float mqHold(float alpha){return Frame.holding?1.0f:alpha;}
}
