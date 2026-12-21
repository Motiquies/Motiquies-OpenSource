package moe.motiquies.framepacing.mix;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import java.util.concurrent.ConcurrentMap;
import io.netty.buffer.CompositeByteBuf;
@Mixin(targets="com.seibel.distanthorizons.core.multiplayer.fullData.FullDataPayloadReceiver",remap=false)
public interface BufferView {
 @Accessor("buffersById") ConcurrentMap<Integer,CompositeByteBuf> mq$buffers();
}
