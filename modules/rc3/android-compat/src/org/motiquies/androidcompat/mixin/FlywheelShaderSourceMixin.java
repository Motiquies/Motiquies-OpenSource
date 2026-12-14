package org.motiquies.androidcompat.mixin;

import org.motiquies.androidcompat.AndroidMixinGate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

@Pseudo
@Mixin(targets = "dev.engine_room.flywheel.backend.gl.GlCompat", remap = false)
public class FlywheelShaderSourceMixin {
    @ModifyVariable(method = "safeShaderSource(ILjava/lang/CharSequence;)V", at = @At("HEAD"),
            argsOnly = true, remap = false, require = 1)
    private static CharSequence motiquies$locateTransparencyOutputs(CharSequence source) {
        String shader = source.toString();
        if (!shader.contains("_flw_coeffs") || !AndroidMixinGate.usesKryptonWrapper()) {
            return source;
        }
        // The coefficient textures occupy attachments 0 through 3 in Flywheel.
        return shader.replaceAll("(?m)^([ \\t]*)out[ \\t]+vec4[ \\t]+_flw_coeffs([0-3])[ \\t]*;",
                "$1layout(location = $2) out vec4 _flw_coeffs$2;");
    }
}
