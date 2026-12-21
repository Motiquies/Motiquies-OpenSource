package moe.motiquies.framepacing.mix;
import moe.motiquies.framepacing.RadarMemo;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import net.minecraft.world.entity.LivingEntity;
@Mixin(targets="io.redspace.ironsspellbooks.item.curios.CurioBaseItem",remap=false)
abstract class RingMemo {
 @Inject(method="isEquippedBy",at=@At("HEAD"),require=1,cancellable=true,remap=false)
 private void mqRead(LivingEntity who,CallbackInfoReturnable<Boolean> ci){
  if(RadarMemo.applies(this,who)){
   Boolean b=RadarMemo.lookup();if(b!=null)ci.setReturnValue(b);
  }
 }
 @Inject(method="isEquippedBy",at=@At("RETURN"),require=1,remap=false)
 private void mqLearn(LivingEntity who,CallbackInfoReturnable<Boolean> ci){
  if(RadarMemo.applies(this,who))RadarMemo.remember(ci.getReturnValue());
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
