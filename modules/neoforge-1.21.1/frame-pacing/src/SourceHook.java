package moe.motiquies.framepacing.mix;
import moe.motiquies.dhfast.TerrainSource;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
@Pseudo
@Mixin(targets="com.seibel.distanthorizons.common.render.openGl.glObject.shader.GlShader",remap=false)
abstract class SourceHook {
 @ModifyVariable(method="safeShaderSource(ILjava/lang/CharSequence;)V",at=@At("HEAD"),argsOnly=true,ordinal=0,require=0)
 private static CharSequence mqs$earlyClip(CharSequence source){
    return TerrainSource.patch(source);
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
