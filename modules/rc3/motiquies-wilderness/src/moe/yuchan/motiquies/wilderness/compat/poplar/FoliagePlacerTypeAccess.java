package moe.yuchan.motiquies.wilderness.compat.poplar;

import com.mojang.serialization.MapCodec;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacerType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(FoliagePlacerType.class)
public interface FoliagePlacerTypeAccess {
    @Invoker("<init>")
    static <P extends FoliagePlacer> FoliagePlacerType<P> create(MapCodec<P> codec) {
        throw new AssertionError();
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
