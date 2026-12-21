package moe.motiquies.framepacing.mix;
import java.io.File;
import java.util.concurrent.ConcurrentHashMap;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.seibel.distanthorizons.core.wrapperInterfaces.world.IClientLevelWrapper;
import moe.motiquies.framepacing.CachePath;
import net.neoforged.fml.loading.FMLPaths;

@Mixin(targets="com.seibel.distanthorizons.core.file.structure.ClientOnlySaveStructure",remap=false)
abstract class ShortDatabase {
 @Inject(method="getSaveFolder",at=@At("RETURN"),cancellable=true)
 private void mq$cache(CallbackInfoReturnable<File> cr){
   if(File.separatorChar=='\\' && cr.getReturnValue()!=null)
     cr.setReturnValue(CachePath.resolve(FMLPaths.GAMEDIR.get(),cr.getReturnValue()));
 }
}

@Mixin(targets="com.seibel.distanthorizons.core.level.DhClientLevel",remap=false)
abstract class RegisterAfterLoad {
 @Unique private boolean mq$deferred;
 @Shadow private void registerNetworkHandlers(){throw new AssertionError();}
 @Unique private boolean mq$constructed;
 @Inject(method="registerNetworkHandlers",at=@At("HEAD"),cancellable=true)
 private void mq$defer(CallbackInfo ci){if(!mq$constructed){mq$deferred=true;ci.cancel();}}
 @Inject(method="<init>",at=@At("RETURN"))
 private void mq$ready(CallbackInfo ci){
   mq$constructed=true;
   if(mq$deferred){mq$deferred=false;registerNetworkHandlers();}
 }
}

@Mixin(targets="com.seibel.distanthorizons.core.world.DhClientWorld",remap=false)
abstract class LoadBackoff {
 @Unique private final ConcurrentHashMap<String,Long> mq$retry=new ConcurrentHashMap<>();
 @Inject(method="createClientLevel",at=@At("HEAD"),cancellable=true)
 private void mq$guard(IClientLevelWrapper w,CallbackInfoReturnable<?> ci){
   if(w==null||mq$retry.isEmpty())return;
   String key=w.getDhIdentifier();if(key==null)return;
   Long deadline=mq$retry.get(key);
   if(deadline!=null){
     if(System.nanoTime()-deadline<0)ci.setReturnValue(null);
     else mq$retry.remove(key,deadline);
   }
 }
 @Inject(method="createClientLevel",at=@At(value="INVOKE",target="Lcom/seibel/distanthorizons/core/api/internal/ClientApi;showChatMessageNextFrame(Ljava/lang/String;)V"))
 private void mq$failure(IClientLevelWrapper w,CallbackInfoReturnable<?> ci){
   if(w!=null && w.getDhIdentifier()!=null)mq$retry.put(w.getDhIdentifier(),System.nanoTime()+60_000_000_000L);
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
