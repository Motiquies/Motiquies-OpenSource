package moe.yuchan.motiquies.portal;

import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.companion.math.BoundingBox3d;
import dev.ryanhcode.sable.sublevel.SubLevel;
import java.util.Comparator;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.village.poi.PoiManager;
import net.minecraft.world.entity.ai.village.poi.PoiTypes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.border.WorldBorder;
import net.minecraft.world.level.portal.DimensionTransition;
import net.minecraft.world.phys.Vec3;

public final class MovingPortalLookup {
    private MovingPortalLookup() {}

    public static Optional<BlockPos> find(ServerLevel level, BlockPos target, boolean toNether, WorldBorder border) {
        int radius = toNether ? 16 : 128;
        var worldSearch = new BoundingBox3d(target.getX() - radius, level.getMinBuildHeight(), target.getZ() - radius,
                target.getX() + radius + 1, level.getMaxBuildHeight(), target.getZ() + radius + 1);
        Candidate nearest = null;
        var ordering = Comparator.comparingDouble(Candidate::distance).thenComparingDouble(Candidate::height);
        for (SubLevel vessel : Sable.HELPER.getAllIntersecting(level, worldSearch)) {
            if (vessel.isRemoved()) continue;
            var pose = vessel.logicalPose();
            var localSearch = worldSearch.transformInverse(pose, new BoundingBox3d(worldSearch));
            for (var holder : vessel.getPlot().getLoadedChunks()) {
                var chunk = holder.getPos();
                if (chunk.getMaxBlockX() + 1 < localSearch.minX() || chunk.getMinBlockX() > localSearch.maxX()
                        || chunk.getMaxBlockZ() + 1 < localSearch.minZ() || chunk.getMinBlockZ() > localSearch.maxZ()) {
                    continue;
                }
                var candidate = level.getPoiManager().getInChunk(poi -> poi.is(PoiTypes.NETHER_PORTAL), chunk, PoiManager.Occupancy.ANY)
                        .map(record -> record.getPos())
                        .filter(local -> holder.getChunk().getBlockState(local).is(Blocks.NETHER_PORTAL))
                        .map(local -> Candidate.of(local, pose.transformPosition(local.getCenter()), target, radius, border))
                        .flatMap(Optional::stream).min(ordering);
                if (candidate.isPresent() && (nearest == null || ordering.compare(candidate.get(), nearest) < 0)) {
                    nearest = candidate.get();
                }
            }
        }
        return Optional.ofNullable(nearest).map(Candidate::localPosition);
    }

    public static DimensionTransition projectExit(DimensionTransition transition, WorldBorder border) {
        var level = transition.newLevel();
        var vessel = Sable.HELPER.getContaining(level, transition.pos());
        if (vessel == null || vessel.isRemoved()) return transition;
        var pose = vessel.logicalPose();
        var position = pose.transformPosition(transition.pos());
        if (!border.isWithinBounds(BlockPos.containing(position))) return null;
        var facing = pose.transformNormal(Vec3.directionFromRotation(transition.xRot(), transition.yRot()));
        float yaw = (float) (Mth.atan2(-facing.x, facing.z) * Mth.RAD_TO_DEG);
        float pitch = (float) (-Mth.atan2(facing.y, facing.horizontalDistance()) * Mth.RAD_TO_DEG);
        return new DimensionTransition(level, position, pose.transformNormal(transition.speed()), yaw, pitch,
                transition.missingRespawnBlock(), DimensionTransition.PLAY_PORTAL_SOUND.then(DimensionTransition.PLACE_PORTAL_TICKET));
    }

    private record Candidate(BlockPos localPosition, double distance, double height) {
        private static Optional<Candidate> of(BlockPos local, Vec3 global, BlockPos target, int radius, WorldBorder border) {
            var projected = BlockPos.containing(global);
            if (Math.abs(projected.getX() - target.getX()) > radius || Math.abs(projected.getZ() - target.getZ()) > radius
                    || !border.isWithinBounds(projected)) {
                return Optional.empty();
            }
            return Optional.of(new Candidate(local, global.distanceToSqr(target.getCenter()), global.y));
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/wilderness-sable-portal-compat
 * Purpose, provenance and license terms: see modules/rc3/wilderness-sable-portal-compat/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
