package org.motiquies.androidcompat.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(targets = "io.github.reserveword.imblocker.common.LinuxIMFramework", remap = false)
public class LinuxIMFrameworkMixin {
    @Inject(method = "setState(Z)V", at = @At("HEAD"), cancellable = true, require = 1, remap = false)
    private void motiquies$useAndroidInputMethod(boolean enabled, CallbackInfo callback) {
        callback.cancel();
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/android-compat
 * Purpose, provenance and license terms: see modules/rc3/android-compat/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
