package moe.motiquies.framepacing.mix;
import moe.motiquies.framepacing.Tuning;
import moe.motiquies.framepacing.Frame;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.ParticleEngine;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(Minecraft.class)
abstract class Spread {
 @Unique private ClientLevel mq$source;
 @Unique private net.minecraft.client.renderer.texture.TextureManager mq$texture;
 @Redirect(method="tick",at=@At(value="INVOKE",target="Lnet/minecraft/client/renderer/texture/TextureManager;tick()V"),require=1)
 private void mq$tm(net.minecraft.client.renderer.texture.TextureManager tex){
  var mc=(Minecraft)(Object)this;
  if(Tuning.TEXTURES.on&&Frame.ready(mc)&&mc.level!=null&&mc.screen==null&&mc.getOverlay()==null&&mq$texture==null){
    mq$texture=tex;
  }else tex.tick();
 }
 @Unique private void mq$finishTexture(){
   var t=mq$texture;mq$texture=null;
   if(t!=null){t.tick();}
 }
 @Unique private ParticleEngine mq$engine;
 @Unique private int mq$x,mq$y,mq$z;
 @Unique private void mq$drain(){
  Frame.flushRadar();ClientLevel l=mq$source; ParticleEngine p=mq$engine;
  mq$source=null;mq$engine=null;Frame.holding=false;
  if(l==null||l!=((Minecraft)(Object)this).level)return;
  l.animateTick(mq$x,mq$y,mq$z);
  if(p!=null)p.tick();
 }
 @Inject(method="tick",at=@At("HEAD"),require=1)
 private void mq$before(CallbackInfo c){Frame.ticked=true;mq$finishTexture();mq$drain();}
 @Redirect(method="tick",at=@At(value="INVOKE",target="Lnet/minecraft/client/multiplayer/ClientLevel;animateTick(III)V"),require=1)
 private void mq$ambient(ClientLevel l,int x,int y,int z) {
  if(Tuning.AMBIENT.on&&Frame.ready((Minecraft)(Object)this)){mq$source=l;mq$x=x;mq$y=y;mq$z=z;}
  else l.animateTick(x,y,z);
 }
 @Redirect(method="tick",at=@At(value="INVOKE",target="Lnet/minecraft/client/particle/ParticleEngine;tick()V"),require=1)
 private void mq$particles(ParticleEngine p) {
  if(mq$source!=null){mq$engine=p;Frame.holding=true;}else p.tick();
 }
 @Inject(method="runTick",at=@At(value="INVOKE",target="Lcom/mojang/blaze3d/platform/Window;updateDisplay()V",shift=At.Shift.AFTER),require=1)
 private void mq$spread(boolean render,CallbackInfo c){mq$finishTexture();mq$drain();Frame.ticked=false;}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
