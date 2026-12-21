/*
 * First-party Motiquies Android DH compatibility mixin (recovered from our own
 * published QA JAR; see ../../../../../../../PROVENANCE.md). Target: the
 * relocated zstd-jni Native loader used by Distant Horizons.
 */
package org.motiquies.androiddh.embedded.mixin;

import java.io.File;
import java.lang.System.Logger.Level;
import java.nio.file.Path;
import org.motiquies.androiddh.embedded.AndroidNativeZstd;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Replaces DH's desktop zstd-jni native load with the verified embedded Android
 * library. If zstd is already loaded the method still cancels, matching the
 * original behavior. Shadow method names and descriptors mirror zstd-jni.
 */
@Mixin(
   targets = {"dhcomgithubluben.zstd.util.Native"},
   remap = false
)
abstract class DhZstdLoaderMixin {
   @Shadow
   public static boolean isLoaded() {
      throw new AssertionError();
   }

   @Shadow
   public static void assumeLoaded() {
      throw new AssertionError();
   }

   @Shadow
   private static void loadLibraryFile(String path) {
      throw new AssertionError();
   }

   @Inject(
      method = {"load(Ljava/io/File;)V"},
      at = {@At("HEAD")},
      cancellable = true,
      remap = false
   )
   private static void motiquies$loadAndroidZstd(File originalFile, CallbackInfo callback) {
      if (!isLoaded()) {
         Path embedded = AndroidNativeZstd.prepare();
         loadLibraryFile(embedded.toString());
         assumeLoaded();
         System.getLogger("MotiquiesAndroidDH").log(Level.INFO,
               "Loaded embedded Android Zstd 1.5.7-6 for Distant Horizons");
      }

      callback.cancel();
   }
}
