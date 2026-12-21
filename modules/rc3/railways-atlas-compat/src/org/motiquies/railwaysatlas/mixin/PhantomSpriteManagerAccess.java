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

/*
 * Motiquies Open Source component source: modules/rc3/railways-atlas-compat
 * Purpose, provenance and license terms: see modules/rc3/railways-atlas-compat/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
