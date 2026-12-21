package moe.yuchan.motiquies.wilderness;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.util.valueproviders.IntProvider;
import net.minecraft.world.level.LevelSimulatedReader;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacerType;

final class PoplarCrown extends FoliagePlacer {
    static final MapCodec<PoplarCrown> CODEC = RecordCodecBuilder.mapCodec(instance ->
            foliagePlacerParts(instance).and(instance.group(
                    IntProvider.codec(5, 16).fieldOf("height").forGetter(placer -> placer.height),
                    Codec.floatRange(0, 1).fieldOf("edge_hole_chance").forGetter(placer -> placer.edgeHoleChance)
            )).apply(instance, PoplarCrown::new));

    private final IntProvider height;
    private final float edgeHoleChance;

    private PoplarCrown(IntProvider radius, IntProvider offset, IntProvider height, float edgeHoleChance) {
        super(radius, offset);
        this.height = height;
        this.edgeHoleChance = edgeHoleChance;
    }

    @Override
    protected FoliagePlacerType<?> type() {
        return WildernessNature.POPLAR_CROWN.get();
    }

    @Override
    public int foliageHeight(RandomSource random, int treeHeight, TreeConfiguration config) {
        return height.sample(random);
    }

    @Override
    protected void createFoliage(LevelSimulatedReader level, FoliageSetter setter, RandomSource random,
                                 TreeConfiguration config, int treeHeight, FoliageAttachment attachment,
                                 int crownHeight, int sampledRadius, int offset) {
        BlockPos center = attachment.pos().above(offset);
        int bodyRadius = Math.max(1, sampledRadius + attachment.radiusOffset() - 1);
        boolean widerAlongPositiveDiagonal = random.nextBoolean();
        var pos = new BlockPos.MutableBlockPos();
        for (int y = crownHeight - 1; y >= -1; y--) {
            int fromTop = crownHeight - 1 - y;
            int rowRadius = switch (fromTop) {
                case 0 -> bodyRadius - 2;
                case 1, 2 -> bodyRadius - 1;
                default -> y <= 0 ? bodyRadius - 1 : bodyRadius;
            };
            if (y == -1) {
                rowRadius = Math.clamp(bodyRadius - 2, 1, 2);
            }
            for (int x = -rowRadius; x <= rowRadius; x++) {
                for (int z = -rowRadius; z <= rowRadius; z++) {
                    int absX = Math.abs(x);
                    int absZ = Math.abs(z);
                    boolean narrowRow = fromTop < 2;
                    if (narrowRow && Math.max(absX, absZ) == rowRadius) {
                        continue;
                    }

                    int diagonalLimit = rowRadius;
                    if (x != 0 && z != 0 && ((x > 0) == (z > 0)) == widerAlongPositiveDiagonal) {
                        diagonalLimit++;
                    } else if (narrowRow) {
                        diagonalLimit--;
                    }
                    if (!shouldSkipLocation(random, absX, y, absZ, diagonalLimit, false)) {
                        tryPlaceLeaf(level, setter, random, config, pos.setWithOffset(center, x, y, z));
                    }
                }
            }
        }

        // Wide crowns carry a second, interior tier that follows the four cardinal axes.
        BlockPos upperWhorl = center.above(crownHeight - 4);
        for (Direction direction : Direction.Plane.HORIZONTAL) {
            for (int step = 1; step <= bodyRadius - 4; step++) {
                pos.setWithOffset(upperWhorl, direction.getStepX() * step, 0, direction.getStepZ() * step);
                if (setter.isSet(pos)) {
                    setter.set(pos, config.trunkProvider.getState(random, pos)
                            .trySetValue(RotatedPillarBlock.AXIS, direction.getAxis()));
                }
            }
        }
    }

    @Override
    protected boolean shouldSkipLocation(RandomSource random, int x, int y, int z, int radius, boolean doubleTrunk) {
        int distance = x + z;
        return distance > radius || (distance == radius && random.nextFloat() < edgeHoleChance);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
