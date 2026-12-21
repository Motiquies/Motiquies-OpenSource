package org.motiquies.menus;

import java.util.Locale;
import java.util.stream.Stream;

final class ClientPlatform {
    static final boolean ANDROID = Boolean.getBoolean("motiquies.menus.android")
        || System.getProperty("os.name", "").toLowerCase(Locale.ROOT).contains("android")
        || System.getProperty("java.runtime.name", "").toLowerCase(Locale.ROOT).contains("android")
        || Stream.of("POJAV_NATIVEDIR", "ZALITH_VERSION_CODE", "ZALITH_RENDERER_ID", "MOD_ANDROID_RUNTIME")
            .map(System::getenv).anyMatch(value -> value != null && !value.isBlank())
        || Stream.of("java.home", "user.home").map(key -> System.getProperty(key, ""))
            .anyMatch(path -> path.startsWith("/data/user/") || path.startsWith("/data/data/"));

    private ClientPlatform() {
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
