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
   private static void loadLibraryFile(String var0) {
      throw new AssertionError();
   }

   @Inject(
      method = {"load(Ljava/io/File;)V"},
      at = {@At("HEAD")},
      cancellable = true,
      remap = false
   )
   private static void motiquies$loadAndroidZstd(File var0, CallbackInfo var1) {
      if (!isLoaded()) {
         Path var2 = AndroidNativeZstd.prepare();
         loadLibraryFile(var2.toString());
         assumeLoaded();
         System.getLogger("MotiquiesAndroidDH").log(Level.INFO, "Loaded embedded Android Zstd 1.5.7-6 for Distant Horizons");
      }

      var1.cancel();
   }
}
