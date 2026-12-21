package org.motiquies.android.lowmemory.mixin;

import com.seibel.distanthorizons.core.level.AbstractDhServerLevel;
import com.seibel.distanthorizons.core.level.DhClientServerLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(
   value = {AbstractDhServerLevel.class},
   remap = false
)
public abstract class LocalDhGenerationMixin {
   @Inject(
      method = {"shouldDoWorldGen()Z"},
      at = {@At("HEAD")},
      cancellable = true,
      remap = false
   )
   private void motiquies$skipLocalPreGeneration(CallbackInfoReturnable var1) {
      if ((Object) this instanceof DhClientServerLevel) {
         var1.setReturnValue(false);
      }

   }
}
