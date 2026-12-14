package org.motiquies.jewelryguide;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionResult;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

@Mod(value = "motiquies_jewelry_guide_server", dist = Dist.DEDICATED_SERVER)
public final class JewelryGuideServer {
    private static final ResourceLocation GUIDE =
            ResourceLocation.fromNamespaceAndPath("irons_jewelry", "jewelcrafting_guide");

    public JewelryGuideServer() {
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, JewelryGuideServer::handleGuideUse);
    }

    private static void handleGuideUse(PlayerInteractEvent.RightClickItem event) {
        if (event.getEntity() instanceof ServerPlayer player
                && GUIDE.equals(BuiltInRegistries.ITEM.getKey(event.getItemStack().getItem()))) {
            // Jewelry 1.6.0 opens its own screen on the client. Accept the dedicated server use here.
            player.playSound(SoundEvents.BOOK_PAGE_TURN);
            event.setCancellationResult(InteractionResult.SUCCESS);
            event.setCanceled(true);
        }
    }
}
