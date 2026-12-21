package moe.motiquies.framepacing.mix;
import moe.motiquies.framepacing.Tuning;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import moe.motiquies.framepacing.Frame;

import net.minecraft.world.item.ItemStack;
import net.createmod.catnip.placement.*;
import com.simibubi.create.AllBlocks;
@Mixin(value=PlacementClient.class,remap=false)
abstract class PlacementCache {
 @Unique private static final java.util.IdentityHashMap<IPlacementHelper,Boolean> mq$empty=new java.util.IdentityHashMap<>();
 @Unique private static final java.util.IdentityHashMap<IPlacementHelper,Boolean> mq$shaft=new java.util.IdentityHashMap<>();
 @Unique private static int mq$round;
 @Unique private static Object mq$world;

 @Inject(method="checkHelpers",at=@At("HEAD"),require=1)
 private static void mq$prep(CallbackInfo ci){
    Object world=net.minecraft.client.Minecraft.getInstance().level;
    if(world!=mq$world||++mq$round>=10){
     mq$world=world;mq$round=0;mq$empty.clear();mq$shaft.clear();
    }
 }
 @Redirect(method="checkHelpers",at=@At(value="INVOKE",target="Lnet/createmod/catnip/placement/IPlacementHelper;matchesItem(Lnet/minecraft/world/item/ItemStack;)Z"),require=1)
 private static boolean mq$match(IPlacementHelper h,ItemStack stack){
    if(!Tuning.PLACEMENT.on||!Frame.ready(net.minecraft.client.Minecraft.getInstance()))return h.matchesItem(stack);
    var cache=stack==ItemStack.EMPTY?mq$empty:stack.getCount()==1&&stack.is(AllBlocks.SHAFT.asItem())&&stack.getComponentsPatch().isEmpty()?mq$shaft:null;
    if(cache==null)return h.matchesItem(stack);
    if(cache.get(h)==Boolean.FALSE)return false;
    boolean v=h.matchesItem(stack);
    if(!v)cache.put(h,Boolean.FALSE);
    return v;
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
