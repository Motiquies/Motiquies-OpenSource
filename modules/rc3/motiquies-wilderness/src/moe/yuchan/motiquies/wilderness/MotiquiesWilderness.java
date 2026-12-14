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
