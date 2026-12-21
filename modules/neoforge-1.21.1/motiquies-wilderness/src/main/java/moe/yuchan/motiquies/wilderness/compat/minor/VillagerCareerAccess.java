package moe.yuchan.motiquies.wilderness.compat.minor;

import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(Villager.class)
interface VillagerCareerAccess {
    @Accessor("increaseProfessionLevelOnUpdate")
    boolean motiquies$promotionPending();

    @Accessor("increaseProfessionLevelOnUpdate")
    void motiquies$setPromotionPending(boolean pending);

    @Accessor("updateMerchantTimer")
    void motiquies$setPromotionDelay(int delay);

    @Invoker("increaseMerchantCareer")
    void motiquies$promote();

    @Invoker("resetSpecialPrices")
    void motiquies$resetSpecialPrices();

    @Invoker("updateSpecialPrices")
    void motiquies$updateSpecialPrices(Player player);

    @Invoker("resendOffersToTradingPlayer")
    void motiquies$resendOffers();
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
