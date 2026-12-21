package moe.yuchan.motiquies.wilderness.compat.minor;

import net.minecraft.world.entity.animal.armadillo.Armadillo;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(Armadillo.class)
abstract class ArmadilloSubmersionMixin {
    @Inject(method = "rollUp", at = @At("HEAD"), cancellable = true)
    private void motiquies$avoidRollingInLiquid(CallbackInfo callback) {
        if (((Armadillo) (Object) this).isInLiquid()) {
            callback.cancel();
        }
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
