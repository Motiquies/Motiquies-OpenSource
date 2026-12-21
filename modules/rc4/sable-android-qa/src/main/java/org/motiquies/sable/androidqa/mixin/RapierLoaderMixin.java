package org.motiquies.sable.androidqa.mixin;

import java.lang.System.Logger.Level;
import org.motiquies.sable.androidqa.NativeLibrary;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(
   targets = {"dev.ryanhcode.sable.physics.impl.rapier.Rapier3D"},
   remap = false
)
abstract class RapierLoaderMixin {
   @Inject(
      method = {"loadLibrary()V"},
      at = {@At("HEAD")},
      cancellable = true,
      remap = false
   )
   private static void motiquies$loadAndroidRapier(CallbackInfo var0) {
      System.load(NativeLibrary.prepare().toString());
      var0.cancel();
      System.getLogger("MotiquiesAndroidSable").log(Level.INFO, "Loaded embedded Android Sable Rapier");
   }
}
