package moe.motiquies.framepacing.mix;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import java.util.concurrent.ConcurrentMap;
import io.netty.buffer.CompositeByteBuf;
@Mixin(targets="com.seibel.distanthorizons.core.multiplayer.fullData.FullDataPayloadReceiver",remap=false)
public interface BufferView {
 @Accessor("buffersById") ConcurrentMap<Integer,CompositeByteBuf> mq$buffers();
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
