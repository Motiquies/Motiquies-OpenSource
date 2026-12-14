package moe.yuchan.motiquies.punchytacz;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;

@Mod(value = "motiquies_punchy_tacz_lookup", dist = Dist.CLIENT)
public final class PunchyTaczLookup {
    public PunchyTaczLookup() {
        TaczLookupCache.enable(!"false".equalsIgnoreCase(System.getProperty("motiquies.punchyTaczLookupCache")));
    }
}
