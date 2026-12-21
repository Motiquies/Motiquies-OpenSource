package org.motiquies.tomjei;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;

/** Client-only compatibility layer. The original perf5.2 Tom JAR remains untouched. */
@Mod(value = "motiquies_tom_jei_isolation", dist = Dist.CLIENT)
public final class TomJeiIsolationMod {
    /** The @Mod class is already loaded, making this convenient for a JDI render-thread probe. */
    public static String probeSnapshot() { return TomJeiProbe.snapshot().toString(); }
}
