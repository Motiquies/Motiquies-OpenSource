package dev.migration.kaleidoscope_cookery_scarecrow_compat;

import com.mojang.logging.LogUtils;
import net.neoforged.fml.common.Mod;
import org.slf4j.Logger;

@Mod(KaleidoscopeCookeryScarecrowCompat.MOD_ID)
public final class KaleidoscopeCookeryScarecrowCompat {
    public static final String MOD_ID = "kaleidoscope_cookery_scarecrow_compat";
    private static final Logger LOGGER = LogUtils.getLogger();

    public KaleidoscopeCookeryScarecrowCompat() {
        LOGGER.info("Kaleidoscope Cookery legacy Scarecrow NBT compatibility enabled");
    }
}


/*
 * Motiquies Open Source component source: modules/server-guards/kaleidoscope-cookery-scarecrow-compat
 * Purpose, provenance and license terms: see modules/server-guards/kaleidoscope-cookery-scarecrow-compat/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
