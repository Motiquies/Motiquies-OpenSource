package dev.migration.create_carriage_orientation_guard;

import com.mojang.logging.LogUtils;
import net.minecraft.core.Direction;
import net.neoforged.fml.common.Mod;
import org.slf4j.Logger;

import java.util.UUID;

@Mod(CreateCarriageOrientationGuard.MOD_ID)
public final class CreateCarriageOrientationGuard {
    public static final String MOD_ID = "create_carriage_orientation_guard";
    private static final Logger LOGGER = LogUtils.getLogger();

    public CreateCarriageOrientationGuard() {
        LOGGER.info("Create 6.0.10 carriage orientation runtime guard enabled");
    }

    public static void warnFallback(
            UUID entityUuid,
            Direction raw,
            Direction assemblyDirection,
            Direction resolved
    ) {
        LOGGER.warn(
                "Legacy/invalid carriage InitialOrientation detected for {}: raw={}, assembly={}, resolved={}. "
                        + "This guard is read-only and non-persistent; conversion must normalize the saved enum.",
                entityUuid,
                raw,
                assemblyDirection,
                resolved
        );
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/create-carriage-orientation-guard--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/create-carriage-orientation-guard--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
