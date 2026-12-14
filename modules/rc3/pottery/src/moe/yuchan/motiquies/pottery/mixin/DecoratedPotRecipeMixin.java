package moe.yuchan.motiquies.pottery.mixin;

import moe.yuchan.motiquies.pottery.SherdComponents;
import net.minecraft.core.HolderLookup;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.DecoratedPotRecipe;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(DecoratedPotRecipe.class)
abstract class DecoratedPotRecipeMixin {
    @Inject(method = "assemble(Lnet/minecraft/world/item/crafting/CraftingInput;Lnet/minecraft/core/HolderLookup$Provider;)Lnet/minecraft/world/item/ItemStack;",
            at = @At("RETURN"))
    private void motiquies$saveSherds(CraftingInput input, HolderLookup.Provider registries,
                                     CallbackInfoReturnable<ItemStack> callback) {
        ItemStack pot = callback.getReturnValue();
        if (pot.is(Items.DECORATED_POT)) SherdComponents.preserve(input, registries, pot);
    }
}
