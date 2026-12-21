package moe.motiquies.framepacing.mix;
import moe.motiquies.framepacing.Tuning;
import moe.motiquies.framepacing.Frame;
import net.minecraft.client.Minecraft;
import net.minecraft.world.item.ItemStack;
import net.createmod.catnip.placement.PlacementHelpers;
import net.createmod.catnip.placement.PlacementClient;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
@Mixin(value=PlacementClient.class,remap=false)
abstract class EmptyHands {
 @Shadow private static void checkHelpers(){throw new AssertionError();}
 @Unique private static int mq$size=-1,mq$next;
 @Unique private static boolean mq$unsafe;
 @Unique private static boolean mq$skip(){
  var m=Minecraft.getInstance();var p=m.player;
  if(m.level==null||p==null||p.isShiftKeyDown()||!(m.hitResult instanceof net.minecraft.world.phys.BlockHitResult))return false;
  if(p.getMainHandItem()!=ItemStack.EMPTY||p.getOffhandItem()!=ItemStack.EMPTY){return false;}
  
  if(mq$unsafe)return false;
  var helpers=PlacementHelpers.getHelpersView();
  if(helpers.size()!=mq$size||--mq$next<=0){
   mq$size=helpers.size();mq$next=20;
   for(var helper:helpers)if(helper.matchesItem(ItemStack.EMPTY)){mq$unsafe=true;return false;}
  }
  return true;
 }
 @Redirect(method="tick",at=@At(value="INVOKE",target="Lnet/createmod/catnip/placement/PlacementClient;checkHelpers()V"),require=1)
 private static void mq$placement(){
  if(!Tuning.PLACEMENT.on||!Frame.ready(Minecraft.getInstance())||!mq$skip())checkHelpers();
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
