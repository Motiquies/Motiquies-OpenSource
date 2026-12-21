package moe.yuchan.motiquies.dnd;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import dev.lopyluna.dndesires.content.blocks.kinetics.hydraulic_press.HydraulicPressBE;
import dev.lopyluna.dndesires.content.blocks.kinetics.hydraulic_press.HydraulicPressingBehavior;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(value = HydraulicPressingBehavior.class, remap = false)
abstract class PressCycle {
    // Upstream schedules the charge before the press knows whether its basin can commit.
    // Leave the belt and in-world paths, the progress counter and saved NextTick alone.
    @WrapWithCondition(method = "tick()V", at = @At(value = "INVOKE",
            target = "Ldev/lopyluna/dndesires/content/blocks/kinetics/hydraulic_press/HydraulicPressBE;processRecipe()V"),
            require = 1, allow = 1)
    private boolean motiquies$chargeOutsideBasin(HydraulicPressBE press) {
        return !press.pressingBehaviour.onBasin();
    }
}
