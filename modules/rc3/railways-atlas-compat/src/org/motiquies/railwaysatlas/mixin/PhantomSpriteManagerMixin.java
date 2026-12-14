package org.motiquies.railwaysatlas.mixin;

import com.railwayteam.railways.content.custom_tracks.phantom.PhantomSpriteManager;
import net.minecraft.client.renderer.texture.SpriteContents;
import org.motiquies.railwaysatlas.PhantomTrackSprites;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = PhantomSpriteManager.class, remap = false)
abstract class PhantomSpriteManagerMixin {
    @Inject(method = "register(Lnet/minecraft/client/renderer/texture/SpriteContents;)Z", at = @At("HEAD"), cancellable = true)
    private static void motiquies$markWithoutPublishing(SpriteContents sprite, CallbackInfoReturnable<Boolean> result) {
        // Railways uses true to mark the sprite for visibility control. The atlas owns publication.
        result.setReturnValue(PhantomTrackSprites.contains(sprite.name()));
    }
}
