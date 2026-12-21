/*
 * First-party Motiquies Android DH compatibility mixin (recovered from our own
 * published QA JAR; see ../../../../../../../PROVENANCE.md).
 */
package org.motiquies.androiddh.fade.mixin;

import com.seibel.distanthorizons.core.config.Config.Client.Advanced.Debugging;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Skips Distant Horizons' vanilla chunk fade on Android Krypton unless the
 * user explicitly enabled DH's "LOD only" debugging mode. Logs the first skip
 * through a unique flag so the log is not flooded per frame.
 */
@Mixin(
   targets = {"com.seibel.distanthorizons.core.api.internal.ClientApi"},
   remap = false
)
public abstract class DhVanillaFadeMixin {
   @Unique
   private static boolean motiquies$fadeWorkaroundLogged;

   @Inject(
      method = {"shouldRenderFade"},
      at = {@At("HEAD")},
      cancellable = true
   )
   private static void motiquies$skipKryptonVanillaFade(CallbackInfoReturnable<Boolean> callback) {
      if (!(Boolean) Debugging.lodOnlyMode.get()) {
         if (!motiquies$fadeWorkaroundLogged) {
            motiquies$fadeWorkaroundLogged = true;
            LoggerFactory.getLogger("MotiquiesAndroidDh")
                  .info("Skipped DH vanilla chunk fade on Android Krypton");
         }

         callback.setReturnValue(false);
      }
   }
}
