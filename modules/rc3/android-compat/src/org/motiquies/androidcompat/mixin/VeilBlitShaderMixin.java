package org.motiquies.androidcompat.mixin;

import foundry.veil.api.client.render.shader.program.ShaderProgram;
import net.minecraft.resources.ResourceLocation;
import org.motiquies.androidcompat.AndroidMixinGate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(targets = "foundry.veil.api.client.render.VeilRenderSystem", remap = false)
public class VeilBlitShaderMixin {
    @Unique private static boolean motiquies$loggedBlitFallback;

    @Inject(method = "setShader(Lnet/minecraft/resources/ResourceLocation;)Lfoundry/veil/api/client/render/shader/program/ShaderProgram;",
            at = @At("HEAD"), cancellable = true, require = 1, remap = false)
    private static void motiquies$useVanillaBlit(ResourceLocation shader, CallbackInfoReturnable<ShaderProgram> callback) {
        if ("veil".equals(shader.getNamespace()) && "blit_screen".equals(shader.getPath())
                && AndroidMixinGate.usesKryptonWrapper()) {
            if (!motiquies$loggedBlitFallback) {
                motiquies$loggedBlitFallback = true;
                System.getLogger("MotiquiesAndroidCompat").log(System.Logger.Level.INFO,
                        "Using the vanilla screen blit on Android Krypton Wrapper.");
            }
            // Veil's blit hook leaves the vanilla draw active when its shader is unavailable.
            callback.setReturnValue(null);
        }
    }
}
