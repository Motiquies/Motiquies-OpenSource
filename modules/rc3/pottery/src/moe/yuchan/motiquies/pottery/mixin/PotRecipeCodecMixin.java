package moe.yuchan.motiquies.pottery.mixin;

import com.mojang.serialization.MapCodec;
import moe.yuchan.motiquies.pottery.FacetedPotRecipe;
import net.minecraft.world.item.crafting.DecoratedPotRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.SimpleCraftingRecipeSerializer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(SimpleCraftingRecipeSerializer.class)
abstract class PotRecipeCodecMixin {
    @SuppressWarnings("unchecked")
    @Inject(method = "codec", at = @At("RETURN"), cancellable = true)
    private void motiquies$readDirectionalPotRecipe(CallbackInfoReturnable<MapCodec<?>> callback) {
        // Only the existing decorated-pot type accepts the newer JSON fields. Its original stream codec stays intact.
        if ((Object) this == RecipeSerializer.DECORATED_POT_RECIPE) {
            var legacy = (MapCodec<DecoratedPotRecipe>) callback.getReturnValue();
            callback.setReturnValue(FacetedPotRecipe.readBothForms(legacy));
        }
    }
}
