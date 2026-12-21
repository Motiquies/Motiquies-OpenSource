package com.bmt.waypointfire.client;

import com.bmt.waypointfire.WaypointFireEquivalence;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;

@EventBusSubscriber(modid = WaypointFireEquivalence.MOD_ID, bus = EventBusSubscriber.Bus.GAME, value = Dist.CLIENT)
public final class WaypointClientRuntimeEvents {
    private WaypointClientRuntimeEvents() {}

    @SubscribeEvent
    public static void loggingOut(ClientPlayerNetworkEvent.LoggingOut event) {
        ClientWaypointState.clear();
    }
}

/*
 * Motiquies Open Source component source: modules/server-guards/waypoint-fire-equivalence
 * Purpose, provenance and license terms: see modules/server-guards/waypoint-fire-equivalence/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
