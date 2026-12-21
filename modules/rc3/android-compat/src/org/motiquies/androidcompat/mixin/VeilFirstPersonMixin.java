package org.motiquies.androidcompat.mixin;

import org.motiquies.androidcompat.AndroidMixinGate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(targets = "foundry.veil.impl.client.render.pipeline.VeilFirstPersonRenderer", remap = false)
public class VeilFirstPersonMixin {
    @Unique private static boolean motiquies$loggedFallback;

    @Inject(method = "bind(I)V", at = @At("HEAD"), cancellable = true, require = 1, remap = false)
    private static void motiquies$keepMainRenderTarget(int mask, CallbackInfo callback) {
        if (motiquies$requiresFallback()) {
            callback.cancel();
        }
    }

    @Inject(method = "unbind()V", at = @At("HEAD"), cancellable = true, require = 1, remap = false)
    private static void motiquies$skipFirstPersonPostPass(CallbackInfo callback) {
        if (motiquies$requiresFallback()) {
            callback.cancel();
        }
    }

    @Unique
    private static boolean motiquies$requiresFallback() {
        boolean fallback = AndroidMixinGate.usesKryptonWrapper();
        if (fallback && !motiquies$loggedFallback) {
            motiquies$loggedFallback = true;
            System.getLogger("MotiquiesAndroidCompat").log(System.Logger.Level.INFO,
                    "Using the normal first-person render target on Android Krypton Wrapper.");
        }
        return fallback;
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/android-compat
 * Purpose, provenance and license terms: see modules/rc3/android-compat/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
