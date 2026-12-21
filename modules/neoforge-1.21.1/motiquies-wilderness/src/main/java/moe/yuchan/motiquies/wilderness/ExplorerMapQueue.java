package moe.yuchan.motiquies.wilderness;

import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerContainerEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

final class ExplorerMapQueue {
    private static final String REQUEST = "motiquies_wilderness:explorer_request";
    private static final String MISSING = "motiquies_wilderness:explorer_missing";
    private static final int QUEUE_LIMIT = 256;
    private static final int RUNNING_LIMIT = 2;
    private static final int CACHE_LIMIT = 128;
    private static final int MAPS_PER_TICK = 4;
    private static final long TICK_BUDGET_NS = 2_000_000;
    private static final Map<MinecraftServer, ExplorerMapQueue> SERVERS = new HashMap<>();

    record Request(ResourceKey<Level> dimension, ChunkPos origin, TagKey<Structure> destination,
                   ResourceLocation decoration, byte zoom, int radius) {
        CompoundTag save() {
            var tag = new CompoundTag();
            tag.putString("dimension", dimension.location().toString());
            tag.putLong("origin", origin.toLong());
            tag.putString("destination", destination.location().toString());
            tag.putString("decoration", decoration.toString());
            tag.putByte("zoom", zoom);
            tag.putInt("radius", radius);
            return tag;
        }

        static Request load(CompoundTag tag) {
            var dimension = ResourceLocation.tryParse(tag.getString("dimension"));
            var destination = ResourceLocation.tryParse(tag.getString("destination"));
            var decoration = ResourceLocation.tryParse(tag.getString("decoration"));
            byte zoom = tag.getByte("zoom");
            int radius = tag.getInt("radius");
            if (dimension == null || destination == null || decoration == null || zoom < 0 || zoom > 4 || radius < 0 || radius > 12) {
                return null;
            }
            return new Request(ResourceKey.create(Registries.DIMENSION, dimension), new ChunkPos(tag.getLong("origin")),
                    TagKey.create(Registries.STRUCTURE, destination), decoration, zoom, radius);
        }
    }

    private record Running(Request key, ExplorerMapSearch search) {}
    private final ArrayDeque<Request> pending = new ArrayDeque<>();
    private final ArrayDeque<Running> running = new ArrayDeque<>();
    private final Set<Request> scheduled = new HashSet<>();
    private final Map<Request, ExplorerMapSearch.Result> results = new LinkedHashMap<>(16, 0.75f, true);
    private final Map<ServerPlayer, AbstractContainerMenu> watching = new HashMap<>();
    private int materializationTick = -1;
    private int materialized;

    static void register() {
        NeoForge.EVENT_BUS.addListener(ExplorerMapQueue::onTick);
        NeoForge.EVENT_BUS.addListener(ExplorerMapQueue::onMenuOpen);
        NeoForge.EVENT_BUS.addListener(ExplorerMapQueue::onStop);
    }

    static void prepare(ItemStack stack, ServerLevel level, BlockPos origin, ResourceLocation destination,
                        ResourceLocation decoration, byte zoom, int radius) {
        var request = new Request(level.dimension(), new ChunkPos(origin), TagKey.create(Registries.STRUCTURE, destination),
                decoration, zoom, radius);
        CustomData.update(DataComponents.CUSTOM_DATA, stack, data -> data.put(REQUEST, request.save()));
        stack.set(DataComponents.MAX_STACK_SIZE, 1);
        var server = level.getServer();
        if (server.isSameThread()) {
            queue(server).enqueue(request);
        } else {
            server.execute(() -> queue(server).enqueue(request));
        }
    }

    static boolean isPending(ItemStack stack) {
        return stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).contains(REQUEST);
    }

    static void appendState(ItemStack stack, java.util.List<Component> lines) {
        var custom = stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY);
        if (custom.contains(REQUEST)) {
            lines.add(Component.translatable("item.motiquies_wilderness.explorer_map.searching"));
        } else if (custom.contains(MISSING)) {
            lines.add(Component.translatable("item.motiquies_wilderness.explorer_map.no_destination"));
        }
    }

    static void resolve(ItemStack stack, ServerLevel level) {
        var custom = stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY);
        if (!custom.contains(REQUEST)) {
            return;
        }
        var request = Request.load(custom.copyTag().getCompound(REQUEST));
        if (request == null) {
            clearRequest(stack, true);
            return;
        }
        var server = level.getServer();
        var queue = queue(server);
        var result = queue.results.get(request);
        if (result == null) {
            queue.enqueue(request);
            return;
        }
        var source = server.getLevel(request.dimension());
        var icon = BuiltInRegistries.MAP_DECORATION_TYPE.getHolder(request.decoration());
        if (result == ExplorerMapSearch.MISSING || source == null || icon.isEmpty()) {
            clearRequest(stack, true);
            return;
        }
        if (!queue.reserveMap(server.getTickCount())) {
            return;
        }

        var position = result.target();
        var map = MapItemSavedData.createFresh(position.getX(), position.getZ(), request.zoom(), true, true, source.dimension());
        System.arraycopy(result.colors(), 0, map.colors, 0, result.colors().length);
        map.setDirty();
        var id = source.getFreeMapId();
        source.setMapData(id, map);
        stack.set(DataComponents.MAP_ID, id);
        MapItemSavedData.addTargetDecoration(stack, position, "+", icon.get());
        clearRequest(stack, false);
    }

    private static void clearRequest(ItemStack stack, boolean missing) {
        var data = stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
        data.remove(REQUEST);
        if (missing) {
            data.putBoolean(MISSING, true);
        }
        if (data.isEmpty()) {
            stack.remove(DataComponents.CUSTOM_DATA);
        } else {
            stack.set(DataComponents.CUSTOM_DATA, CustomData.of(data));
        }
        stack.set(DataComponents.MAX_STACK_SIZE, stack.getItem().getDefaultInstance().getMaxStackSize());
    }

    private static ExplorerMapQueue queue(MinecraftServer server) {
        return SERVERS.computeIfAbsent(server, unused -> new ExplorerMapQueue());
    }

    private boolean reserveMap(int tick) {
        if (materializationTick != tick) {
            materializationTick = tick;
            materialized = 0;
        }
        if (materialized >= MAPS_PER_TICK) {
            return false;
        }
        materialized++;
        return true;
    }

    private void enqueue(Request request) {
        if (scheduled.size() < QUEUE_LIMIT && !results.containsKey(request) && scheduled.add(request)) {
            pending.addLast(request);
        }
    }

    private static void onMenuOpen(PlayerContainerEvent.Open event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        var menu = event.getContainer();
        if (menu.slots.stream().anyMatch(slot -> isPending(slot.getItem()))) {
            queue(player.serverLevel().getServer()).watching.put(player, menu);
        }
    }

    private static void onTick(ServerTickEvent.Post event) {
        var queue = SERVERS.get(event.getServer());
        if (queue != null) {
            queue.advance(event.getServer());
        }
    }

    private void advance(MinecraftServer server) {
        long deadline = System.nanoTime() + TICK_BUDGET_NS;
        if (running.size() < RUNNING_LIMIT && !pending.isEmpty()) {
            var key = pending.removeFirst();
            var level = server.getLevel(key.dimension());
            if (level == null) {
                complete(key, ExplorerMapSearch.MISSING);
            } else {
                running.addLast(new Running(key, new ExplorerMapSearch(level, key)));
            }
        }
        int active = running.size();
        for (int i = 0; i < active && System.nanoTime() < deadline; i++) {
            var job = running.removeFirst();
            var result = job.search().advance(deadline);
            if (result == null) {
                running.addLast(job);
            } else {
                complete(job.key(), result);
            }
        }

        if (server.getTickCount() % 4 != 0 || watching.isEmpty()) {
            return;
        }
        var watchers = watching.entrySet().iterator();
        while (watchers.hasNext() && System.nanoTime() < deadline) {
            var watch = watchers.next();
            var player = watch.getKey();
            var menu = watch.getValue();
            if (player.isRemoved() || player.containerMenu != menu) {
                watchers.remove();
                continue;
            }
            boolean unresolved = false;
            for (var slot : menu.slots) {
                if (System.nanoTime() >= deadline) {
                    unresolved = true;
                    break;
                }
                var stack = slot.getItem();
                if (isPending(stack)) {
                    resolve(stack, player.serverLevel());
                    // The stack is mutated in-place. Persist the container even if the player leaves it here.
                    if (isPending(stack)) {
                        unresolved = true;
                    } else {
                        slot.setChanged();
                    }
                }
            }
            if (!unresolved) {
                watchers.remove();
            }
        }
    }

    private void complete(Request key, ExplorerMapSearch.Result result) {
        scheduled.remove(key);
        results.put(key, result);
        if (results.size() > CACHE_LIMIT) {
            var entries = results.entrySet().iterator();
            entries.next();
            entries.remove();
        }
    }

    private static void onStop(ServerStoppingEvent event) {
        var queue = SERVERS.remove(event.getServer());
        if (queue != null) {
            queue.running.forEach(job -> job.search().close());
        }
    }

    private ExplorerMapQueue() {}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
