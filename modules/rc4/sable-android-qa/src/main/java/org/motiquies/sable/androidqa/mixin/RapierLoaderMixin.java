/*
 * First-party Motiquies Sable Android QA mixin (recovered from our own QA JAR;
 * see ../../../../../../PROVENANCE.md). Target: Sable's Rapier3D loader.
 */
package org.motiquies.sable.androidqa.mixin;

import java.lang.System.Logger.Level;
import org.motiquies.sable.androidqa.NativeLibrary;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Replaces Sable's built-in native-library load with the verified Android
 * Rapier binary extracted from this module's resources. The original loader is
 * cancelled because desktop Sable normally looks for a JNI library that is not
 * packaged for Android.
 */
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
   private static void motiquies$loadAndroidRapier(CallbackInfo callback) {
      System.load(NativeLibrary.prepare().toString());
      callback.cancel();
      System.getLogger("MotiquiesAndroidSable").log(Level.INFO,
            "Loaded embedded Android Sable Rapier");
   }
}
