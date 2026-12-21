package moe.yuchan.motiquies.punchytacz;

import java.lang.reflect.Method;

public final class TaczLookupCache {
    private static final String IGUN = "com.tacz.guns.api.item.IGun";
    private static volatile boolean active;
    private static volatile TypeLookup gunType;
    private static volatile Lookup findGun;
    private static volatile Lookup gunId;

    private record TypeLookup(ClassLoader caller, Class<?> type) {}

    private record Lookup(Class<?> owner, Class<?> parameter, Method method) {
        boolean matches(Class<?> candidateOwner, Class<?> candidateParameter) {
            return owner == candidateOwner && parameter == candidateParameter;
        }
    }

    private TaczLookupCache() {}

    public static void enable(boolean value) {
        active = value;
    }

    public static boolean enabled() {
        return active;
    }

    public static Class<?> findClass(String name, ClassLoader loader) throws ClassNotFoundException {
        if (!active || !IGUN.equals(name)) return Class.forName(name, true, loader);
        TypeLookup resolved = gunType;
        if (resolved == null || resolved.caller() != loader) {
            resolved = new TypeLookup(loader, Class.forName(name, true, loader));
            gunType = resolved;
        }
        return resolved.type();
    }

    public static Method findMethod(Class<?> owner, String name, Class<?>[] parameters) throws NoSuchMethodException {
        if (!active || gunType == null || owner != gunType.type() || parameters.length != 1) return owner.getMethod(name, parameters);
        if (name.equals("getIGunOrNull")) {
            Lookup existing = findGun;
            if (existing == null || !existing.matches(owner, parameters[0])) {
                existing = new Lookup(owner, parameters[0], owner.getMethod(name, parameters));
                findGun = existing;
            }
            return existing.method();
        }
        if (name.equals("getGunId")) {
            Lookup existing = gunId;
            if (existing == null || !existing.matches(owner, parameters[0])) {
                existing = new Lookup(owner, parameters[0], owner.getMethod(name, parameters));
                gunId = existing;
            }
            return existing.method();
        }
        return owner.getMethod(name, parameters);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/lookup-cache
 * Purpose, provenance and license terms: see modules/rc3/lookup-cache/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
