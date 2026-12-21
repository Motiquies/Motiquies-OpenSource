/*
 * First-party Motiquies Android DH compatibility mixin (recovered from our own
 * published QA JAR; see ../../../../../../../PROVENANCE.md).
 */
package org.motiquies.androiddh.fade.mixin;

import org.motiquies.androiddh.fade.DhQuadSource;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Hook at the return of DH's GL shader loader. If {@link DhQuadSource} rewrote
 * the fullscreen quad vertex shader, log once per load and return the adapted
 * source instead of the original.
 */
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
   private static void motiquies$generateScreenQuad(String path, boolean isInclude,
         CallbackInfoReturnable<String> callback) {
      String original = callback.getReturnValue();
      String adapted = DhQuadSource.apply(path, isInclude, original);
      if (adapted != original) {
         LoggerFactory.getLogger("MotiquiesAndroidDh")
               .info("Enabled vertex-indexed DH fullscreen passes on Android Krypton");
         callback.setReturnValue(adapted);
      }
   }
}
