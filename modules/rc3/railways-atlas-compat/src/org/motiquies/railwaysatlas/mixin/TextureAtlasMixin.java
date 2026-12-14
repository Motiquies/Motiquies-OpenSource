package org.motiquies.railwaysatlas.mixin;

import com.railwayteam.railways.content.custom_tracks.phantom.PhantomSpriteManager;
import java.lang.ref.WeakReference;
import net.minecraft.client.renderer.texture.SpriteLoader;
import net.minecraft.client.renderer.texture.TextureAtlas;
import org.motiquies.railwaysatlas.PhantomTrackSprites;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(TextureAtlas.class)
abstract class TextureAtlasMixin {
    @Inject(method = "upload", at = @At("RETURN"))
    private void motiquies$publishAfterUpload(SpriteLoader.Preparations preparations, CallbackInfo callback) {
        if (!TextureAtlas.LOCATION_BLOCKS.equals(((TextureAtlas) (Object) this).location())) return;

        var sprites = PhantomSpriteManagerAccess.motiquies$readySprites();
        // The atlas has already closed its old sprites and uploaded every new first frame.
        sprites.clear();
        for (var sprite : preparations.regions().values()) {
            var contents = sprite.contents();
            if (PhantomTrackSprites.contains(contents.name())) {
                sprites.put(contents.name(), new WeakReference<>(contents));
            }
        }
        PhantomSpriteManager.firstRun = !sprites.isEmpty();
    }
}
