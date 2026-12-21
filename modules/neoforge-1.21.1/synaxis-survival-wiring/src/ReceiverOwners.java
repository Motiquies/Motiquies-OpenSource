package org.motiquies.synaxiswiring;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

final class ReceiverOwners extends SavedData {
    private static final Factory<ReceiverOwners> FACTORY = new Factory<>(ReceiverOwners::new, ReceiverOwners::load, null);
    private final Map<Long, Receiver> owners = new HashMap<>();

    static ReceiverOwners get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(FACTORY, "motiquies_synaxis_receiver_owners");
    }

    boolean isOwner(BlockPos pos, UUID owner, UUID body) {
        return new Receiver(owner, body).equals(owners.get(pos.asLong()));
    }

    UUID owner(BlockPos pos, UUID body) {
        var receiver = owners.get(pos.asLong());
        return receiver != null && Objects.equals(receiver.body(), body) ? receiver.owner() : null;
    }

    void put(BlockPos pos, UUID owner, UUID body) {
        var receiver = new Receiver(owner, body);
        if (!Objects.equals(owners.put(pos.asLong(), receiver), receiver)) setDirty();
    }

    boolean remove(BlockPos pos) {
        if (owners.remove(pos.asLong()) == null) return false;
        setDirty();
        return true;
    }

    private static ReceiverOwners load(CompoundTag tag, HolderLookup.Provider registries) {
        var data = new ReceiverOwners();
        for (Tag entry : tag.getList("Receivers", Tag.TAG_COMPOUND)) {
            var row = (CompoundTag) entry;
            if (row.contains("Position", Tag.TAG_LONG) && row.hasUUID("Owner")) {
                data.owners.put(row.getLong("Position"), new Receiver(row.getUUID("Owner"), row.hasUUID("Body") ? row.getUUID("Body") : null));
            }
        }
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        var rows = new ListTag();
        owners.forEach((position, receiver) -> {
            var row = new CompoundTag();
            row.putLong("Position", position);
            row.putUUID("Owner", receiver.owner());
            if (receiver.body() != null) row.putUUID("Body", receiver.body());
            rows.add(row);
        });
        tag.put("Receivers", rows);
        return tag;
    }

    private record Receiver(UUID owner, UUID body) {}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-survival-wiring
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-survival-wiring/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
