package org.motiquies.restaurantworkpoint.mixin;

import com.github.tartaricacid.touhoulittlemaid.entity.passive.EntityMaid;
import com.mastermarisa.maid_restaurant.cooktask.PotCookTask;
import com.mastermarisa.maid_restaurant.data.TagBlock;
import java.util.List;
import java.util.function.Predicate;
import java.util.stream.Stream;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.AABB;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(value = PotCookTask.class, remap = false)
public abstract class PotWorkpointMixin {
    @Shadow
    public abstract boolean isValidWorkBlock(ServerLevel level, EntityMaid maid, BlockPos pot);

    @Redirect(method = "searchWorkBlock", at = @At(value = "INVOKE",
            target = "Ljava/util/stream/Stream;filter(Ljava/util/function/Predicate;)Ljava/util/stream/Stream;"),
            require = 1, allow = 1, remap = false)
    private Stream<BlockPos> motiquies$filterReadyPots(Stream<BlockPos> candidates, Predicate<BlockPos> nativePredicate,
            ServerLevel level, EntityMaid maid, int horizontalRange, int verticalRange) {
        // Keep the original reservation and distance rules. Reject unusable pots before the nearest is selected.
        return candidates.filter(pot -> nativePredicate.test(pot)
                && motiquies$isLoaded(level, pot)
                && isValidWorkBlock(level, maid, pot)
                && motiquies$hasNativeChair(level, maid, pot));
    }

    @Unique
    private static boolean motiquies$isLoaded(ServerLevel level, BlockPos pos) {
        return level.getChunkSource().getChunkNow(pos.getX() >> 4, pos.getZ() >> 4) != null;
    }

    @Unique
    private static boolean motiquies$hasNativeChair(ServerLevel level, EntityMaid maid, BlockPos pot) {
        for (Direction side : Direction.Plane.HORIZONTAL) {
            BlockPos chair = pot.below().relative(side);
            if (motiquies$isLoaded(level, chair) && level.getBlockState(chair).is(TagBlock.SIT_BLOCK)) {
                List<EntityMaid> occupants = level.getEntitiesOfClass(EntityMaid.class, new AABB(chair));
                if (occupants.isEmpty() || (occupants.size() == 1 && occupants.getFirst().equals(maid))) {
                    return true;
                }
            }
        }
        return false;
    }
}
