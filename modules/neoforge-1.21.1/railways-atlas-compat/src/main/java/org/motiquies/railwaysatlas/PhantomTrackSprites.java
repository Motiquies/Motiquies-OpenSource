package org.motiquies.railwaysatlas;

import net.minecraft.resources.ResourceLocation;

public final class PhantomTrackSprites {
    private PhantomTrackSprites() {}

    public static boolean contains(ResourceLocation name) {
        return "railways".equals(name.getNamespace()) && name.getPath().startsWith("block/track/phantom/");
    }
}
