package moe.motiquies.framepacing.mix;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import com.seibel.distanthorizons.core.multiplayer.client.ClientNetworkState;
import com.seibel.distanthorizons.core.network.messages.fullData.FullDataPartialUpdateMessage;

@Mixin(targets="com.seibel.distanthorizons.core.level.DhClientLevel",remap=false)
abstract class PartialUpdate {
 @Shadow @Final private ClientNetworkState networkState;
 @Unique private long mq$nextLog;
 @Unique private int mq$missing;
 @Inject(method="lambda$registerNetworkHandlers$0",at=@At(value="INVOKE",target="Lcom/seibel/distanthorizons/core/multiplayer/fullData/FullDataPayloadReceiver;decodeDataSource(Lcom/seibel/distanthorizons/core/multiplayer/fullData/FullDataPayload;)Lcom/seibel/distanthorizons/core/sql/dto/FullDataSourceV2DTO;"),cancellable=true,require=1)
 private void mq$check(FullDataPartialUpdateMessage msg,CallbackInfo ci){
   var view=(BufferView)(Object)networkState.fullDataPayloadReceiver;
   if(msg.payload!=null && view.mq$buffers().containsKey(msg.payload.dtoBufferId))return;
   // DH cannot decode a missing buffer. Never touch a real buffer or fabricate a success.
   ci.cancel();
   mq$missing++;
   long now=System.nanoTime();
   if(mq$nextLog==0||now-mq$nextLog>=0){
     System.getLogger("Motiquies").log(System.Logger.Level.WARNING,"DH incomplete partial updates skipped since last warning: "+mq$missing);
     mq$nextLog=now+60_000_000_000L;mq$missing=0;
   }
 }
}
