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
