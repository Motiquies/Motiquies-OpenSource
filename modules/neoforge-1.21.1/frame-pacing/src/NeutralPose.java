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
