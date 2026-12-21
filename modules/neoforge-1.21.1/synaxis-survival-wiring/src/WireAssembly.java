package org.motiquies.synaxiswiring;

import com.verr1.synaxis.content.blocks.controlchair.ControlChairBlockEntity;
import com.verr1.synaxis.foundation.controllerwire.ControllerWireNetworkManager;
import com.verr1.synaxis.foundation.controllerwire.ControllerWireNetworkManager.ConnectionView;
import com.verr1.synaxis.foundation.network.SynaxisPackets;
import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.api.SubLevelAssemblyHelper.AssemblyTransform;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

public final class WireAssembly {
    private final ServerLevel level;
    private final AssemblyTransform transform;
    private final List<BlockPos> blocks = new ArrayList<>();
    private final Map<BlockPos, ReceiverMove> receivers = new HashMap<>();
    private final List<ConnectionView> links = new ArrayList<>();

    private WireAssembly(ServerLevel level, AssemblyTransform transform) {
        this.level = level;
        this.transform = transform;
    }

    public static WireAssembly capture(ServerLevel level, AssemblyTransform transform, Iterable<BlockPos> blocks) {
        var movement = new WireAssembly(level, transform);
        blocks.forEach(pos -> movement.blocks.add(pos.immutable()));
        if (transform.getLevel() != level) return movement;

        Set<BlockPos> locations = new HashSet<>(movement.blocks);
        var owners = ReceiverOwners.get(level);
        for (BlockPos old : locations) {
            UUID owner = owners.owner(old, bodyId(level, old));
            if (owner == null) continue;
            var state = level.getBlockState(old);
            BlockPos next = transform.apply(old);
            if (SurvivalWiring.receiver(state) && !locations.contains(next)) {
                movement.receivers.put(old, new ReceiverMove(next, state.getBlock(), owner));
            }
        }
        if (movement.receivers.isEmpty()) return movement;

        for (var link : ControllerWireNetworkManager.get(level).connections()) {
            var receiver = movement.receivers.get(link.sink());
            if (receiver != null && locations.contains(link.source()) && !locations.contains(transform.apply(link.source()))
                    && level.getBlockEntity(link.source()) instanceof ControlChairBlockEntity chair
                    && SurvivalWiring.ownsChair(chair, receiver.owner())) {
                movement.links.add(link);
            }
        }
        return movement;
    }

    public List<BlockPos> blocks() {
        return blocks;
    }

    public void restore() {
        if (receivers.isEmpty()) return;
        var owners = ReceiverOwners.get(level);
        var moved = new HashSet<BlockPos>();
        receivers.forEach((old, receiver) -> {
            if (level.getBlockState(old).isAir() && level.getBlockState(receiver.next()).is(receiver.block())) {
                owners.remove(old);
                owners.put(receiver.next(), receiver.owner(), bodyId(level, receiver.next()));
                moved.add(old);
            }
        });
        boolean changed = false;
        for (var link : links) {
            if (!moved.contains(link.sink()) || !level.getBlockState(link.source()).isAir()) continue;
            var receiver = receivers.get(link.sink());
            var source = transform.apply(link.source());
            var sink = receiver.next();
            if (Sable.HELPER.getContaining(level, source) != Sable.HELPER.getContaining(level, sink)
                    || !(level.getBlockEntity(source) instanceof ControlChairBlockEntity chair)
                    || !SurvivalWiring.ownsChair(chair, receiver.owner())) continue;
            ControllerWireNetworkManager.clearSignals(level, source);
            changed |= ControllerWireNetworkManager.createConnection(level, source, sink,
                    transform.getRotation().rotate(link.direction()), link.channel()).isSuccess();
        }
        if (changed) SynaxisPackets.syncControllerWireInDimension(level);
    }

    private static UUID bodyId(ServerLevel level, BlockPos position) {
        var body = Sable.HELPER.getContaining(level, position);
        return body == null ? null : body.getUniqueId();
    }

    private record ReceiverMove(BlockPos next, Block block, UUID owner) {}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-survival-wiring
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-survival-wiring/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
