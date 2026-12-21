package moe.yuchan.motiquies.wilderness.compat.minor;

import java.util.IdentityHashMap;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.MerchantMenu;
import net.minecraft.world.inventory.MerchantResultSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.trading.Merchant;
import net.minecraft.world.item.trading.MerchantOffer;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(MerchantResultSlot.class)
abstract class VillagerTradeRefreshMixin {
    @Shadow @Final private Merchant merchant;

    @Inject(method = "onTake", at = @At("TAIL"))
    private void motiquies$promoteAfterSettledTrade(Player player, ItemStack result, CallbackInfo callback) {
        if (!(player instanceof ServerPlayer serverPlayer) || !(merchant instanceof Villager villager)
                || villager.getType() != EntityType.VILLAGER || villager.getTradingPlayer() != serverPlayer
                || !(serverPlayer.containerMenu instanceof MerchantMenu menu)
                || ((ActiveMerchantMenuAccess) menu).motiquies$merchant() != villager) {
            return;
        }

        VillagerCareerAccess career = (VillagerCareerAccess) villager;
        if (!career.motiquies$promotionPending()) {
            return;
        }

        // Existing special prices can include adjustments from this session or other mods.
        // Apply normal prices to the new offers without stacking discounts on old offers.
        var existingPrices = new IdentityHashMap<MerchantOffer, Integer>();
        for (MerchantOffer offer : villager.getOffers()) {
            existingPrices.put(offer, offer.getSpecialPriceDiff());
        }

        career.motiquies$setPromotionPending(false);
        career.motiquies$setPromotionDelay(0);
        career.motiquies$promote();
        villager.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 200, 0));

        if (serverPlayer.containerMenu != menu || villager.getTradingPlayer() != serverPlayer) {
            return;
        }
        career.motiquies$resetSpecialPrices();
        try {
            career.motiquies$updateSpecialPrices(serverPlayer);
        } finally {
            existingPrices.forEach(MerchantOffer::setSpecialPriceDiff);
        }

        menu.slotsChanged(((ActiveMerchantMenuAccess) menu).motiquies$tradeContainer());
        career.motiquies$resendOffers();
    }
}
