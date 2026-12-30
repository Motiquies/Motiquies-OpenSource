package org.motiquies.motion.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.block.entity.GunSmithTableBlockEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import org.motiquies.motion.Workshop;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(targets = "com.tacz.guns.client.renderer.block.GunSmithTableRenderer", remap = false)
abstract class GunSmithTableMixin {
    @Inject(method = "render(Lcom/tacz/guns/block/entity/GunSmithTableBlockEntity;FLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;II)V",
            at = @At("HEAD"), cancellable = true, require = 0)
    private void motiquies$checkView(GunSmithTableBlockEntity entity, float partialTick, PoseStack pose,
                              MultiBufferSource sink, int light, int overlay, CallbackInfo ci) {
        if (Workshop.outsideView(entity, pose)) ci.cancel();
    }
}
