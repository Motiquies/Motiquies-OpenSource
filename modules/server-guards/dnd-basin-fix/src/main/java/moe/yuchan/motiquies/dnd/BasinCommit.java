package moe.yuchan.motiquies.dnd;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.simibubi.create.content.processing.basin.BasinOperatingBlockEntity;
import dev.lopyluna.dndesires.content.blocks.kinetics.hydraulic_press.HydraulicPressBE;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(value = BasinOperatingBlockEntity.class, remap = false)
abstract class BasinCommit {
    // Use the actual return value of Create's transaction. tryProcessInBasin alone
    // returns true even if the ingredients were withdrawn while the head was moving.
    @ModifyExpressionValue(method = "applyBasinRecipe()V", at = @At(value = "INVOKE",
            target = "Lcom/simibubi/create/content/processing/basin/BasinRecipe;apply(Lcom/simibubi/create/content/processing/basin/BasinBlockEntity;Lnet/minecraft/world/item/crafting/Recipe;)Z"),
            require = 1, allow = 1)
    private boolean motiquies$commitCharge(boolean applied) {
        if (applied && (Object) this instanceof HydraulicPressBE press
                && press.getLevel() != null && !press.getLevel().isClientSide) {
            press.processRecipe();
            press.setChanged();
        }
        return applied;
    }
}
