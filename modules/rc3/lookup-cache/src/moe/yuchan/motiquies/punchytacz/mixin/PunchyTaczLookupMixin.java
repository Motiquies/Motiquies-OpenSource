package moe.yuchan.motiquies.punchytacz.mixin;

import java.lang.reflect.Method;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import moe.yuchan.motiquies.punchytacz.TaczLookupCache;
import punchy.compat.TaczBlacklistCompat;

@Mixin(value = TaczBlacklistCompat.class, remap = false)
abstract class PunchyTaczLookupMixin {
    @Redirect(method = "resolveGunId", at = @At(value = "INVOKE", target = "Ljava/lang/Class;forName(Ljava/lang/String;)Ljava/lang/Class;"),
            require = 1, allow = 1)
    private static Class<?> motiquies$cacheGunClass(String name) throws ClassNotFoundException {
        return TaczLookupCache.findClass(name, TaczBlacklistCompat.class.getClassLoader());
    }

    @Redirect(method = "resolveGunId", at = @At(value = "INVOKE", target = "Ljava/lang/Class;getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;"),
            require = 2, allow = 2)
    private static Method motiquies$cacheGunMethod(Class<?> receiver, String name, Class<?>[] parameters) throws NoSuchMethodException {
        return TaczLookupCache.findMethod(receiver, name, parameters);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/lookup-cache
 * Purpose, provenance and license terms: see modules/rc3/lookup-cache/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
