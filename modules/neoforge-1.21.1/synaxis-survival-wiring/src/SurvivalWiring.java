package org.motiquies.synaxiswiring;

import com.verr1.synaxis.content.blocks.controlchair.ControlChairBlockEntity;
import com.verr1.synaxis.foundation.controllerwire.ControllerWireNetworkManager;
import com.verr1.synaxis.foundation.network.SynaxisPackets;
import com.verr1.synaxis.registry.SynaxisItems;
import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.sublevel.SubLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import org.joml.Vector3d;

import java.util.UUID;

@Mod("motiquies_synaxis_survival_wiring")
public final class SurvivalWiring {
    private static final String PANEL_OWNER = "MotiquiesSynaxisPanelOwner";
    private static final int MAX_LINK_LENGTH = 32;

    public SurvivalWiring() {
        NeoForge.EVENT_BUS.register(this);
    }

    @SubscribeEvent
    public void registerCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(ChairAccess.command());
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void recordReceiverPlacement(BlockEvent.EntityPlaceEvent event) {
        if (event.getEntity() instanceof ServerPlayer player && player.getAbilities().mayBuild
                && event.getLevel() instanceof ServerLevel level && receiver(event.getPlacedBlock())) {
            var body = Sable.HELPER.getContaining(level, event.getPos());
            ReceiverOwners.get(level).put(event.getPos(), player.getUUID(), body == null ? null : body.getUniqueId());
        }
    }

    public static boolean allows(ServerPlayer player, BlockPos start, BlockPos end) {
        if (player.isSpectator() || !player.getAbilities().mayBuild || !player.getMainHandItem().is(SynaxisItems.CONTROLLER_WIRE_CABLE)) return false;
        if (player.hasPermissions(2)) return true;
        ServerLevel level = player.serverLevel();
        if (!level.hasChunkAt(start) || !level.hasChunkAt(end) || start.distSqr(end) > MAX_LINK_LENGTH * MAX_LINK_LENGTH) return false;
        var source = level.getBlockEntity(start);
        if (!(source instanceof ControlChairBlockEntity chair) || !ChairAccess.has(chair, player.getUUID(), ChairAccess.WIRE)) return false;
        SubLevel body = Sable.HELPER.getContaining(level, start);
        if (body != Sable.HELPER.getContaining(level, end)) return false;
        if (!receiver(level.getBlockState(end)) || !ReceiverOwners.get(level).isOwner(end, chairOwner(chair), body == null ? null : body.getUniqueId())) return false;
        BlockPos worldStart = actualPosition(start, body);
        BlockPos worldEnd = actualPosition(end, body);
        return worldStart != null && worldEnd != null && level.isInWorldBounds(worldStart) && level.isInWorldBounds(worldEnd)
                && level.getWorldBorder().isWithinBounds(worldStart) && level.getWorldBorder().isWithinBounds(worldEnd)
                && level.mayInteract(player, worldStart) && level.mayInteract(player, worldEnd)
                && player.canInteractWithBlock(worldEnd, 1.0);
    }

    public static boolean receiver(BlockState state) {
        return state.is(Blocks.PISTON) || state.is(Blocks.STICKY_PISTON) || state.is(Blocks.REDSTONE_LAMP)
                || state.is(Blocks.DISPENSER) || state.is(Blocks.DROPPER);
    }

    public static boolean hasChairOwner(ControlChairBlockEntity chair) {
        return chairOwner(chair) != null;
    }

    public static boolean ownsChair(ControlChairBlockEntity chair, UUID player) {
        return player.equals(chairOwner(chair));
    }

    static UUID chairOwner(ControlChairBlockEntity chair) {
        var data = chair.getPersistentData();
        return data.hasUUID(PANEL_OWNER) ? data.getUUID(PANEL_OWNER) : null;
    }

    static boolean canReachChair(ServerPlayer player, BlockPos pos) {
        var level = player.serverLevel();
        var world = actualPosition(pos, Sable.HELPER.getContaining(level, pos));
        return world != null && level.isInWorldBounds(world) && level.getWorldBorder().isWithinBounds(world)
                && level.mayInteract(player, world) && player.canInteractWithBlock(world, 1.0);
    }

    public static void forgetReceiver(ServerLevel level, BlockPos pos) {
        if (!ReceiverOwners.get(level).remove(pos)) return;
        boolean changed = false;
        for (var wire : ControllerWireNetworkManager.get(level).connections()) {
            if (wire.sink().equals(pos)) {
                changed |= ControllerWireNetworkManager.removeConnection(level, wire.source(), pos, wire.direction(), wire.channel());
            }
        }
        if (changed) SynaxisPackets.syncControllerWireInDimension(level);
    }

    private static BlockPos actualPosition(BlockPos logical, SubLevel body) {
        if (body == null) return logical;
        var point = new Vector3d(logical.getX() + .5, logical.getY() + .5, logical.getZ() + .5);
        body.logicalPose().transformPosition(point);
        return point.isFinite() ? BlockPos.containing(point.x, point.y, point.z) : null;
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-survival-wiring
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-survival-wiring/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
