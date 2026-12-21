package moe.yuchan.motiquies.wilderness;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;

final class PoplarLeaves extends LeavesBlock {
    private final String color;

    PoplarLeaves(Properties properties, String color) {
        super(properties);
        this.color = color;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        super.animateTick(state, level, pos, random);
        if (random.nextInt(12) != 0) {
            return;
        }
        BlockPos below = pos.below();
        BlockState supporting = level.getBlockState(below);
        if (supporting.getCollisionShape(level, below).isEmpty()
                && !supporting.isFaceSturdy(level, below, Direction.UP)) {
            level.addParticle(WildernessNature.poplarLeafParticle(color), pos.getX() + random.nextDouble(),
                    pos.getY() - 0.02, pos.getZ() + random.nextDouble(), 0, 0, 0);
        }
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
