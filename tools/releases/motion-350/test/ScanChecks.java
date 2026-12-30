package org.motiquies.motion;

import java.util.HashMap;
import java.util.concurrent.CompletableFuture;

public final class ScanChecks {
    private static void check(boolean condition) {
        if (!condition) throw new AssertionError();
    }

    public static void main(String[] args) {
        var modVersions = new HashMap<>(Support.CLIENT);
        check(Support.supported(modVersions::get));
        for (String key : Support.CLIENT.keySet()) {
            var old = modVersions.remove(key);
            check(!Support.supported(modVersions::get));
            modVersions.put(key, old + ".unknown");
            check(!Support.supported(modVersions::get));
            modVersions.put(key, old);
        }
        var local = new Object();
        var remote = new Object();
        var item = new Object();
        check(RadarPass.forPlayer(local) == null);
        var first = RadarPass.enter(local);
        try {
            check(RadarPass.forPlayer(remote) == null);
            check(RadarPass.forPlayer(null) == null);
            check(!first.has(item) && !first.has(null));
            check(first.remember(item, true));
            check(first.value() && first.has(item));
            check(!first.has(new Object()));
            check(CompletableFuture.supplyAsync(() -> RadarPass.forPlayer(local) == null).join());
            var second = RadarPass.enter(remote);
            try {
                check(RadarPass.forPlayer(local) == null);
                check(!second.has(item));
                check(!second.remember(item, false) && second.has(item) && !second.value());
                throw new IllegalStateException("simulate scan exception");
            } catch (IllegalStateException expected) {
                check(expected.getMessage().equals("simulate scan exception"));
            } finally {
                second.exit();
            }
            check(RadarPass.forPlayer(local) == first);
            check(first.has(item) && first.value());
        } finally {
            first.exit();
        }
        check(RadarPass.forPlayer(local) == null);
        var next = RadarPass.enter(local);
        try {
            check(!next.has(item));
            check(!next.remember(item, false));
            check(!next.value() && next.has(item));
        } finally {
            next.exit();
        }
        System.out.println("Version, scan scope, equipment change, nesting, worker and exceptional return passed");
    }
}
