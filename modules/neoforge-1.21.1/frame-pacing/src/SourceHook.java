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
