package org.motiquies.railwaysatlas.mixin;

import com.railwayteam.railways.content.custom_tracks.phantom.PhantomSpriteManager;
import java.lang.ref.WeakReference;
import java.util.Map;
import net.minecraft.client.renderer.texture.SpriteContents;
import net.minecraft.resources.ResourceLocation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(value = PhantomSpriteManager.class, remap = false)
public interface PhantomSpriteManagerAccess {
    @Accessor("map")
    static Map<ResourceLocation, WeakReference<SpriteContents>> motiquies$readySprites() {
        throw new AssertionError();
    }
}
