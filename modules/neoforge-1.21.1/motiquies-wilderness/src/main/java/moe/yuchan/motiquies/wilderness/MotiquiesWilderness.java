package moe.yuchan.motiquies.wilderness;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;

@Mod(MotiquiesWilderness.MOD_ID)
public final class MotiquiesWilderness {
    public static final String MOD_ID = "motiquies_wilderness";

    public MotiquiesWilderness(IEventBus modBus) {
        WildernessBuilding.register(modBus);
        WildernessBoats.register(modBus);
        WildernessBeds.register(modBus);
        WildernessExploration.register(modBus);
        WildernessCushions.register(modBus);
        WildernessNature.register(modBus);
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
