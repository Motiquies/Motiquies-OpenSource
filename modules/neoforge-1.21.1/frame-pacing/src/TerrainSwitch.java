package moe.motiquies.framepacing.mix;

import org.lwjgl.opengl.GL20;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import moe.motiquies.framepacing.Tuning;

@Pseudo
@Mixin(targets="com.seibel.distanthorizons.common.render.openGl.terrain.GlDhTerrainShaderProgram_neoforge",remap=false)
abstract class TerrainSwitch {
 @Shadow public abstract int getId();
 @Unique private int mq$program=-1,mq$location=-1,mq$previous=-1;

 @Inject(method="fillUniformData",at=@At("RETURN"),require=0)
 private void mq$apply(CallbackInfo ci){
   int id=getId();
   if(id<=0)return;
   if(mq$program!=id){
     mq$program=id;
     mq$location=GL20.glGetUniformLocation(id,"mqsUseEarly");
     mq$previous=-1;
   }
   if(mq$location<0)return;
   int next=Tuning.DH.on?1:0;
   if(next!=mq$previous){
     GL20.glUniform1i(mq$location,next);
     mq$previous=next;
     System.getLogger("Motiquies-DH").log(System.Logger.Level.INFO,"DH terrain optimization {0}",next==1?"ON":"OFF");
   }
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
