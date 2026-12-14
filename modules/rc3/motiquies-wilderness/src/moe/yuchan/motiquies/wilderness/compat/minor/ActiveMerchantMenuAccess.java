package moe.yuchan.motiquies.wilderness.compat.minor;

import net.minecraft.world.inventory.MerchantContainer;
import net.minecraft.world.inventory.MerchantMenu;
import net.minecraft.world.item.trading.Merchant;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(MerchantMenu.class)
interface ActiveMerchantMenuAccess {
    @Accessor("trader")
    Merchant motiquies$merchant();

    @Accessor("tradeContainer")
    MerchantContainer motiquies$tradeContainer();
}
