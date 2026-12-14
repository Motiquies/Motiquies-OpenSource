package moe.yuchan.motiquies.wilderness.compat.poplar;

import com.mojang.serialization.MapCodec;
import net.minecraft.world.level.levelgen.feature.trunkplacers.TrunkPlacer;
import net.minecraft.world.level.levelgen.feature.trunkplacers.TrunkPlacerType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(TrunkPlacerType.class)
public interface TrunkPlacerTypeAccess {
    @Invoker("<init>")
    static <P extends TrunkPlacer> TrunkPlacerType<P> create(MapCodec<P> codec) {
        throw new AssertionError();
    }
}
