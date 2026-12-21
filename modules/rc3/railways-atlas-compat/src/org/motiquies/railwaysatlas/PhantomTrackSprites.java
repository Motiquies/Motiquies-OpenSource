package org.motiquies.railwaysatlas;

import net.minecraft.resources.ResourceLocation;

public final class PhantomTrackSprites {
    private PhantomTrackSprites() {}

    public static boolean contains(ResourceLocation name) {
        return "railways".equals(name.getNamespace()) && name.getPath().startsWith("block/track/phantom/");
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/railways-atlas-compat
 * Purpose, provenance and license terms: see modules/rc3/railways-atlas-compat/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
