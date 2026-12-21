package org.motiquies.menus;

import java.util.Locale;
import java.util.Map;
import net.minecraft.client.multiplayer.ServerData;

public final class RouteNames {
    private record Region(String chinese, String english) {
    }

    private static final Map<String, Region> KNOWN = Map.of(
        "mc.322142.xyz", new Region("上海", "Shanghai"),
        "frp-web.com:43765", new Region("镇江", "Zhenjiang"),
        "frp-tag.com:26963", new Region("湖北", "Hubei"),
        "mcxz.322142.xyz:25566", new Region("徐州", "Xuzhou"),
        "mcb.322142.xyz:25566", new Region("北京", "Beijing"),
        "mcus.322142.xyz:25566", new Region("美国", "United States")
    );

    private RouteNames() {
    }

    static boolean known(ServerData server) {
        return KNOWN.containsKey(endpoint(server.ip));
    }

    public static String title(ServerData server, boolean chinese) {
        Region region = KNOWN.get(endpoint(server.ip));
        return region == null ? server.name : chinese ? region.chinese() : region.english();
    }

    private static String endpoint(String address) {
        String normalized = address.strip().toLowerCase(Locale.ROOT);
        return normalized.endsWith(":25565") ? normalized.substring(0, normalized.length() - 6) : normalized;
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
