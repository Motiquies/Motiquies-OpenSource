package org.motiquies.androidcompat.mixin;

import foundry.veil.api.client.render.shader.compiler.VeilShaderSource;
import org.motiquies.androidcompat.AndroidMixinGate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(targets = "foundry.veil.impl.client.render.shader.compiler.DirectShaderCompiler", remap = false)
public class VeilShaderCompilerMixin {
    @Redirect(method = "compile(ILfoundry/veil/api/client/render/shader/compiler/VeilShaderSource;)"
            + "Lfoundry/veil/api/client/render/shader/compiler/CompiledShader;",
            at = @At(value = "INVOKE",
                    target = "Lfoundry/veil/api/client/render/shader/compiler/VeilShaderSource;sourceCode()Ljava/lang/String;"),
            remap = false, require = 1)
    private String motiquies$adaptShaderSource(VeilShaderSource input) {
        String source = input.sourceCode();
        var id = input.sourceId();
        if (id == null || !AndroidMixinGate.usesKryptonWrapper()) {
            return source;
        }
        String path = id.getPath();
        if (path.startsWith("pinwheel/shaders/program/")) {
            path = path.substring("pinwheel/shaders/program/".length());
        }
        return switch (id.getNamespace() + ":" + path) {
            case "veil:light/area", "veil:light/area.vsh" -> source.replaceAll(
                    "min\\s*\\(\\s*cos\\s*\\(\\s*Angle\\s*\\)\\s*,\\s*0\\s*\\)\\s*,\\s*1(?=\\s*\\))",
                    "min(cos(Angle), 0.0), 1.0");
            case "veil:light/directional", "veil:light/directional.fsh" -> motiquies$compareAlphaAsFloat(source);
            case "veil:light/point", "veil:light/point.fsh" -> motiquies$compareAlphaAsFloat(source).replaceAll(
                    "(clamp\\s*\\(\\s*)uv(?=\\s*/\\s*256\\.0+\\b)", "$1vec2(uv)");
            case "simulated:end_sea", "simulated:end_sea.vsh" -> source.replaceAll(
                    "shadowTexCoord\\s*=\\s*UV2\\s*;", "shadowTexCoord = vec2(UV2);");
            default -> source;
        };
    }

    @Unique
    private static String motiquies$compareAlphaAsFloat(String source) {
        return source.replaceAll("albedoColor\\s*\\.\\s*a\\s*==\\s*0(?=\\s*\\))", "albedoColor.a == 0.0");
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/android-compat
 * Purpose, provenance and license terms: see modules/rc3/android-compat/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
