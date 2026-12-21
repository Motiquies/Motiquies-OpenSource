package org.motiquies.androiddh.fade.mixin;

import org.motiquies.androiddh.fade.DhQuadSource;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(
   targets = {"com.seibel.distanthorizons.common.render.openGl.glObject.shader.GlShader"},
   remap = false
)
public abstract class DhScreenQuadMixin {
   @Inject(
      method = {"loadFile"},
      at = {@At("RETURN")},
      cancellable = true
   )
   private static void motiquies$generateScreenQuad(String var0, boolean var1, CallbackInfoReturnable var2) {
      String var3 = (String)var2.getReturnValue();
      String var4 = DhQuadSource.apply(var0, var1, var3);
      if (var4 != var3) {
         LoggerFactory.getLogger("MotiquiesAndroidDh").info("Enabled vertex-indexed DH fullscreen passes on Android Krypton");
         var2.setReturnValue(var4);
      }

   }
}
