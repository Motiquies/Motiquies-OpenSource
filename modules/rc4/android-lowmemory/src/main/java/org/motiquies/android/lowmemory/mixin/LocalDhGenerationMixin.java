/*
 * First-party Motiquies Android low-memory mixin (recovered from our own QA JAR;
 * see ../../../../../../../PROVENANCE.md). Target: Distant Horizons.
 */
package org.motiquies.android.lowmemory.mixin;

import com.seibel.distanthorizons.core.level.AbstractDhServerLevel;
import com.seibel.distanthorizons.core.level.DhClientServerLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Prevents an integrated client-server DH level from doing local world
 * generation on low-memory Android devices; the dedicated server level is
 * left untouched.
 */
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
   private void motiquies$skipLocalPreGeneration(CallbackInfoReturnable<Boolean> callback) {
      // The explicit (Object) cast keeps javac happy for the recovered generic
      // mixin target without changing the runtime type check.
      if ((Object) this instanceof DhClientServerLevel) {
         callback.setReturnValue(false);
      }
   }
}
