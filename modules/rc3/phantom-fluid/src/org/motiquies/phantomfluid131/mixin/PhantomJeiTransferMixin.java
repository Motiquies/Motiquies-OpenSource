package org.motiquies.phantomfluid131.mixin;

import com.simibubi.create.content.logistics.stockTicker.CraftableBigItemStack;
import com.yision.fluidlogistics.content.logistics.stockTicker.FluidCraftableBigItemStack;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Recipe;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(targets = "com.yision.phantom.compat.jei.TunablePortableTickerTransferHandler", remap = false)
public class PhantomJeiTransferMixin {
    // The first construction is followed by setCustomRecipeData. The ordinary branch has its own allocation.
    @Redirect(method = "transferRecipeOnClient(Lcom/yision/phantom/item/ticker/TunablePortableTickerMenu;"
            + "Lnet/minecraft/world/item/crafting/RecipeHolder;"
            + "Lmezz/jei/api/gui/ingredient/IRecipeSlotsView;Lnet/minecraft/world/entity/player/Player;ZZ)"
            + "Lmezz/jei/api/recipe/transfer/IRecipeTransferError;",
            at = @At(value = "NEW", ordinal = 0,
                    target = "(Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/item/crafting/Recipe;)"
                            + "Lcom/simibubi/create/content/logistics/stockTicker/CraftableBigItemStack;"),
            require = 1, allow = 1, remap = false)
    private CraftableBigItemStack motiquies$createFluidRecipeEntry(ItemStack stack, Recipe<?> recipe) {
        return new FluidCraftableBigItemStack(stack, recipe);
    }
}
