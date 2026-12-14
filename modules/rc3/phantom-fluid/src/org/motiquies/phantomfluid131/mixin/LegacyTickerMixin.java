package org.motiquies.phantomfluid131.mixin;

import com.yision.fluidlogistics.item.CompressedTankItem;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;

@Mixin(targets = "com.kreidev.cmpackagecouriers.compat.fluidlogistics.CFLBridge", remap = false)
public class LegacyTickerMixin {
    @Overwrite(remap = false)
    public static boolean isVirtualFluid(ItemStack stack) {
        return CompressedTankItem.isFluidStack(stack);
    }
}
