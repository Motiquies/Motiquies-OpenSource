package dev.migration.cctweakedguard;

import com.mojang.logging.LogUtils;
import net.neoforged.fml.common.Mod;
import org.slf4j.Logger;

@Mod(CCTweakedStartupGuard.MOD_ID)
public final class CCTweakedStartupGuard {
    public static final String MOD_ID = "cctweaked_startup_guard";
    public static final long ORIGINAL_STARTUP_TIMEOUT_SECONDS = 30L;
    public static final long EXTENDED_STARTUP_TIMEOUT_SECONDS = 120L;
    public static final long NORMAL_LUA_TIMEOUT_MILLIS = 7_000L;
    public static final long NORMAL_LUA_ABORT_GRACE_MILLIS = 1_500L;
    public static final long ORIGINAL_SHUTDOWN_TIMEOUT_SECONDS = 1L;
    public static final long EXTENDED_SHUTDOWN_TIMEOUT_SECONDS = 30L;

    private static final Logger LOGGER = LogUtils.getLogger();

    public CCTweakedStartupGuard() {
        LOGGER.info("CC:Tweaked 1.120.0 startup/shutdown guard enabled");
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/cctweaked-startup-shutdown-guard--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/cctweaked-startup-shutdown-guard--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
