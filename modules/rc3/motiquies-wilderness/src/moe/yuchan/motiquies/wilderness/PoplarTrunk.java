package moe.yuchan.motiquies.wilderness;

import java.util.List;
import java.util.function.BiConsumer;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.util.valueproviders.IntProvider;
import net.minecraft.world.level.LevelSimulatedReader;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer.FoliageAttachment;
import net.minecraft.world.level.levelgen.feature.trunkplacers.TrunkPlacer;
import net.minecraft.world.level.levelgen.feature.trunkplacers.TrunkPlacerType;

final class PoplarTrunk extends TrunkPlacer {
    static final MapCodec<PoplarTrunk> CODEC = RecordCodecBuilder.mapCodec(instance ->
            trunkPlacerParts(instance).and(instance.group(
                    IntProvider.codec(0, 8).fieldOf("tip_length").forGetter(placer -> placer.tipLength),
                    IntProvider.codec(1, 4).fieldOf("branch_count").forGetter(placer -> placer.branchCount)
            )).apply(instance, PoplarTrunk::new));

    private final IntProvider tipLength;
    private final IntProvider branchCount;

    private PoplarTrunk(int baseHeight, int heightRandA, int heightRandB, IntProvider tipLength,
                        IntProvider branchCount) {
        super(baseHeight, heightRandA, heightRandB);
        this.tipLength = tipLength;
        this.branchCount = branchCount;
    }

    @Override
    protected TrunkPlacerType<?> type() {
        return WildernessNature.POPLAR_TRUNK.get();
    }

    @Override
    public List<FoliageAttachment> placeTrunk(LevelSimulatedReader level, BiConsumer<BlockPos, BlockState> setter,
                                              RandomSource random, int height, BlockPos base,
                                              TreeConfiguration config) {
        setDirtAt(level, setter, random, base.below(), config);
        for (int y = 0; y < height; y++) {
            placeLog(level, setter, random, base.above(y), config);
        }

        int crownBase = Math.max(1, height - tipLength.sample(random));
        BlockPos whorl = base.above(crownBase - 1);
        var directions = Direction.Plane.HORIZONTAL.shuffledCopy(random);
        int count = branchCount.sample(random);
        for (Direction direction : directions.subList(0, count)) {
            placeLog(level, setter, random, whorl.relative(direction), config,
                    state -> state.trySetValue(RotatedPillarBlock.AXIS, direction.getAxis()));
        }
        return List.of(new FoliageAttachment(base.above(crownBase), 0, false));
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
