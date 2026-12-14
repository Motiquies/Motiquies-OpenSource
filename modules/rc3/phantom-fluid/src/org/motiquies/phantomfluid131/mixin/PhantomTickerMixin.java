package org.motiquies.phantomfluid131.mixin;

import com.simibubi.create.content.logistics.BigItemStack;
import com.simibubi.create.content.logistics.stockTicker.CraftableBigItemStack;
import com.yision.fluidlogistics.api.packager.PackageResourceCrafting;
import com.yision.fluidlogistics.api.packager.PackageResourceCraftingData;
import com.yision.fluidlogistics.client.FluidTooltipHelper;
import com.yision.fluidlogistics.content.logistics.fluidPackage.FluidPackageResourceType;
import com.yision.fluidlogistics.item.CompressedTankItem;
import com.yision.fluidlogistics.util.FluidAmountHelper;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.fluids.FluidStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(targets = "com.yision.phantom.compat.fluidlogistics.FluidLogisticsTickerLoadedCompat", remap = false)
public class PhantomTickerMixin {
    @Overwrite(remap = false)
    public static boolean isVirtualFluidStack(ItemStack stack) {
        return CompressedTankItem.isFluidStack(stack);
    }

    @Overwrite(remap = false)
    public static ItemStack virtualTank(FluidStack fluid) {
        return FluidPackageResourceType.createFluidKey(fluid);
    }

    @Redirect(method = {"outputTarget", "lambda$getCandidates$2"}, at = @At(value = "INVOKE", target =
            "Lcom/yision/fluidlogistics/item/CompressedTankItem;setFluidVirtual(Lnet/minecraft/world/item/ItemStack;Lnet/neoforged/neoforge/fluids/FluidStack;)V"),
            require = 2, allow = 2, remap = false)
    private static void motiquies$writeFluidKey(ItemStack stack, FluidStack normalizedFluid) {
        // Both Phantom callers already supply a fresh compressed tank and a 1 mB copy.
        CompressedTankItem.setFluid(stack, normalizedFluid);
    }

    @Redirect(method = "tooltipLines", at = @At(value = "INVOKE", target =
            "Lcom/yision/fluidlogistics/client/FluidTooltipHelper;getVirtualCompressedTankTooltipLines(Lnet/minecraft/world/item/ItemStack;)Ljava/util/List;"),
            require = 1, allow = 1, remap = false)
    private static List<Component> motiquies$fluidTooltip(ItemStack stack) {
        return FluidTooltipHelper.getCompressedTankTooltipLines(stack, false);
    }

    @Redirect(method = "adjustStockTickerFluidRequestAmount", at = @At(value = "INVOKE", target =
            "Lcom/yision/fluidlogistics/util/FluidAmountHelper;adjustStockTickerFluidRequestAmount(IZZZIII)I"),
            require = 1, allow = 1, remap = false)
    private static int motiquies$adjustFluidRequest(int amount, boolean increase, boolean shift, boolean control,
            int minimum, int maximum, int scale) {
        return FluidAmountHelper.adjustStockKeeperFluidRequestAmount(amount, increase, shift, control, minimum, maximum, scale);
    }

    @Overwrite(remap = false)
    public static boolean hasCustomRecipeData(CraftableBigItemStack stack) {
        return PackageResourceCrafting.has(stack);
    }

    @Overwrite(remap = false)
    public static int customOutputCount(CraftableBigItemStack stack) {
        return PackageResourceCrafting.get(stack).map(PackageResourceCraftingData::outputCount).orElse(0);
    }

    @Overwrite(remap = false)
    public static int customTransferLimit(CraftableBigItemStack stack) {
        return PackageResourceCrafting.get(stack).map(PackageResourceCraftingData::transferLimit).orElse(0);
    }

    @Overwrite(remap = false)
    public static List<BigItemStack> customRequirements(CraftableBigItemStack stack) {
        return PackageResourceCrafting.get(stack).map(PackageResourceCraftingData::requirements).orElseGet(List::of);
    }

    @Overwrite(remap = false)
    public static void setCustomRecipeData(CraftableBigItemStack stack, int outputCount, int transferLimit,
            List<BigItemStack> requirements) {
        PackageResourceCrafting.set(stack, new PackageResourceCraftingData(outputCount, transferLimit, requirements));
    }

    @Overwrite(remap = false)
    public static int recipeStep(CraftableBigItemStack stack, boolean shift, boolean control) {
        var data = PackageResourceCrafting.get(stack).orElse(null);
        if (data == null) return 1;
        int outputCount = Math.max(1, data.outputCount());
        if (shift) return Math.max(outputCount, data.transferLimit());
        return control ? outputCount * 10 : outputCount;
    }
}
