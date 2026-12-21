package com.bmt.waypointfire.client;

import com.bmt.waypointfire.network.WaypointDeltaPayload;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

public final class ClientWaypointState {
    private static final Map<UUID, WaypointDeltaPayload> WAYPOINTS = new HashMap<>();

    private ClientWaypointState() {}

    public static void apply(WaypointDeltaPayload payload) {
        switch (payload.operation()) {
            case ADD, UPDATE -> WAYPOINTS.put(payload.id(), payload);
            case REMOVE -> WAYPOINTS.remove(payload.id());
            case CLEAR -> WAYPOINTS.clear();
        }
    }

    public static void clear() {
        WAYPOINTS.clear();
    }

    static Iterable<WaypointDeltaPayload> entries() {
        return WAYPOINTS.values();
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/waypoint-fire-equivalence--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/waypoint-fire-equivalence--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
