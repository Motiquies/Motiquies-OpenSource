package moe.motiquies.framepacing.mix;
import moe.motiquies.framepacing.Tuning;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import moe.motiquies.framepacing.Frame;

import org.joml.Quaternionf;
import com.mojang.blaze3d.vertex.PoseStack;
@Mixin(targets="com.tacz.guns.client.model.bedrock.BedrockPart",remap=false)
abstract class NeutralPose {
 @Redirect(method="translateAndRotateAndScale",at=@At(value="INVOKE",target="Lcom/mojang/blaze3d/vertex/PoseStack;translate(FFF)V"),require=2)
 private void mq$move(PoseStack stack,float x,float y,float z){
  if(Frame.depth>0 && Tuning.TRANSFORMS.on && x==0&&y==0&&z==0)return;
  stack.translate(x,y,z);
 }
 @Redirect(method="translateAndRotateAndScale",at=@At(value="INVOKE",target="Lcom/mojang/blaze3d/vertex/PoseStack;mulPose(Lorg/joml/Quaternionf;)V"),require=4)
 private void mq$rotate(PoseStack stack,Quaternionf q){
  if(Frame.depth>0 && Tuning.TRANSFORMS.on && q.x==0&&q.y==0&&q.z==0&&q.w==1)return;
  stack.mulPose(q);
 }
 @Redirect(method="translateAndRotateAndScale",at=@At(value="INVOKE",target="Lcom/mojang/blaze3d/vertex/PoseStack;scale(FFF)V"),require=1)
 private void mq$scale(PoseStack stack,float x,float y,float z){
  if(Frame.depth>0 && Tuning.TRANSFORMS.on && x==1&&y==1&&z==1)return;
  stack.scale(x,y,z);
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
