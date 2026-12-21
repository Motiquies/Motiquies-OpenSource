package com.bmt.waypointfire.client;

import com.bmt.waypointfire.WaypointFireEquivalence;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;

@EventBusSubscriber(modid = WaypointFireEquivalence.MOD_ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class WaypointClientEvents {
    private WaypointClientEvents() {}

    @SubscribeEvent
    public static void registerGuiLayer(RegisterGuiLayersEvent event) {
        event.registerAboveAll(
            ResourceLocation.fromNamespaceAndPath(WaypointFireEquivalence.MOD_ID, "locator_bar"),
            WaypointHud::render
        );
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/waypoint-fire-equivalence--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/waypoint-fire-equivalence--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
