package moe.yuchan.motiquies.punchytacz;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;

@Mod(value = "motiquies_punchy_tacz_lookup", dist = Dist.CLIENT)
public final class PunchyTaczLookup {
    public PunchyTaczLookup() {
        TaczLookupCache.enable(!"false".equalsIgnoreCase(System.getProperty("motiquies.punchyTaczLookupCache")));
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/lookup-cache
 * Purpose, provenance and license terms: see modules/rc3/lookup-cache/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
