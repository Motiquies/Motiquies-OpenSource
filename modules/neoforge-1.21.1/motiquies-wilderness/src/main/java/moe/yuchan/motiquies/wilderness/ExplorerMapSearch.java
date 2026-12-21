package moe.yuchan.motiquies.wilderness;

import com.mojang.logging.LogUtils;
import net.minecraft.Util;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ChunkResult;
import net.minecraft.server.level.ChunkLevel;
import net.minecraft.server.level.FullChunkStatus;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicLong;

final class ExplorerMapSearch {
    static final Result MISSING = new Result(null, null);
    private static final TicketType<Long> SEARCH_TICKET = TicketType.create("motiquies_explorer_map", Long::compareTo, 400);
    private static final int START_TICKET_DISTANCE = ChunkLevel.byStatus(FullChunkStatus.FULL)
            - ChunkLevel.byStatus(ChunkStatus.STRUCTURE_STARTS);
    private static final AtomicLong NEXT_TICKET = new AtomicLong();

    record Result(BlockPos target, byte[] colors) {}

    private record Placement(RandomSpreadStructurePlacement distribution, List<Structure> targets) {}
    private record Candidate(ChunkPos chunk, Placement placement) {
        boolean hasTarget(ChunkAccess access) {
            if (access == null) {
                return false;
            }
            for (Structure target : placement.targets()) {
                var start = access.getStartForStructure(target);
                if (start != null && start.isValid()) {
                    return true;
                }
            }
            return false;
        }
    }

    private final ServerLevel level;
    private final long ticketKey = NEXT_TICKET.incrementAndGet();
    private final ChunkPos origin;
    private final byte zoom;
    private final int radius;
    private final ChunkGeneratorStructureState placementState;
    private final List<Placement> placements;
    private int ring;
    private int placementIndex;
    private int offset;
    private BlockPos bestOnRing;
    private BlockPos target;
    private ExplorerMapPreview preview;
    private Candidate waitingFor;
    private CompletableFuture<ChunkResult<ChunkAccess>> chunkFuture;
    private int requestedChunks;

    ExplorerMapSearch(ServerLevel level, ExplorerMapQueue.Request request) {
        this.level = level;
        origin = request.origin();
        zoom = request.zoom();
        radius = request.radius();
        placementState = level.getChunkSource().getGeneratorState();
        var byPlacement = new LinkedHashMap<RandomSpreadStructurePlacement, List<Structure>>();
        var registry = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        registry.getTag(request.destination()).ifPresent(tag -> tag.stream().forEach(holder -> {
            for (var placement : placementState.getPlacementsForStructure(holder)) {
                if (placement instanceof RandomSpreadStructurePlacement random) {
                    byPlacement.computeIfAbsent(random, unused -> new ArrayList<>()).add(holder.value());
                }
            }
        }));
        placements = byPlacement.entrySet().stream().map(entry -> new Placement(entry.getKey(), entry.getValue())).toList();
        LogUtils.getLogger().debug("Explorer map {} starts at {} with {} placements", request.destination(), origin, placements.size());
    }

    Result advance(long deadline) {
        if (preview != null) {
            return preview.advance(deadline) ? new Result(target, preview.colors()) : null;
        }
        if (placements.isEmpty()) {
            return MISSING;
        }
        if (chunkFuture != null) {
            if (!chunkFuture.isDone()) {
                return null;
            }
            var finished = chunkFuture.isCompletedExceptionally() ? null : chunkFuture.getNow(null);
            releaseTicket();
            if (finished != null && waitingFor.hasTarget(finished.orElse(null))) {
                accept(waitingFor);
            } else {
                LogUtils.getLogger().debug("Explorer map checked {} without a start: {}", waitingFor.chunk(),
                        finished == null ? "chunk future failed" : finished.getError());
            }
            waitingFor = null;
            chunkFuture = null;
        }

        for (int attempts = 0; attempts < 48 && System.nanoTime() < deadline; attempts++) {
            if (placementIndex == placements.size()) {
                if (bestOnRing != null) {
                    target = bestOnRing;
                    preview = new ExplorerMapPreview(level, target, zoom);
                    return null;
                }
                if (++ring > radius) {
                    LogUtils.getLogger().debug("Explorer map search finished without a start after requesting {} chunks", requestedChunks);
                    return MISSING;
                }
                placementIndex = 0;
            }
            int cells = ring == 0 ? 1 : ring * 8;
            if (offset >= cells) {
                nextPlacement();
                continue;
            }
            Candidate candidate = candidateAtOffset(placements.get(placementIndex), offset++);
            var chunk = candidate.chunk();
            if (!level.getWorldBorder().isWithinBounds(chunk)) {
                continue;
            }
            var source = level.getChunkSource();
            var loaded = source.getChunkNow(chunk.x, chunk.z);
            if (loaded != null) {
                if (candidate.hasTarget(loaded)) {
                    accept(candidate);
                }
                continue;
            }
            if (!candidate.placement().distribution().isStructureChunk(placementState, chunk.x, chunk.z)
                    || !couldStart(candidate)) {
                continue;
            }
            waitingFor = candidate;
            requestedChunks++;
            // The cache's own UNKNOWN ticket can expire before background loading finishes.
            // Keep only the structure-start status alive while this request is outstanding.
            source.addRegionTicket(SEARCH_TICKET, chunk, START_TICKET_DISTANCE, ticketKey);
            // In 1.21.1 the main-thread overload waits via managedBlock. The worker overload
            // enqueues the request to the vanilla chunk executor and returns its future.
            chunkFuture = CompletableFuture.supplyAsync(
                    () -> source.getChunkFuture(chunk.x, chunk.z, ChunkStatus.STRUCTURE_STARTS, true), Util.backgroundExecutor())
                    .thenCompose(future -> future);
            return null;
        }
        return null;
    }

    private boolean couldStart(Candidate candidate) {
        for (Structure structure : candidate.placement().targets()) {
            if (!(structure instanceof CampStructure camp) || camp.couldStartAt(level, candidate.chunk())) {
                return true;
            }
        }
        return false;
    }

    void close() {
        if (waitingFor != null) {
            releaseTicket();
        }
    }

    private void releaseTicket() {
        level.getChunkSource().removeRegionTicket(SEARCH_TICKET, waitingFor.chunk(), START_TICKET_DISTANCE, ticketKey);
    }

    private void accept(Candidate candidate) {
        var location = candidate.placement().distribution().getLocatePos(candidate.chunk());
        LogUtils.getLogger().debug("Explorer map found a start at {}", location);
        var start = origin.getMiddleBlockPosition(0);
        if (bestOnRing == null || location.distSqr(start) < bestOnRing.distSqr(start)) {
            bestOnRing = location;
        }
        nextPlacement();
    }

    private void nextPlacement() {
        placementIndex++;
        offset = 0;
    }

    private Candidate candidateAtOffset(Placement placement, int index) {
        int dx;
        int dz;
        if (index <= 2 * ring) {
            dx = -ring;
            dz = index - ring;
        } else if (index < 6 * ring - 1) {
            int interior = index - (2 * ring + 1);
            dx = -ring + 1 + interior / 2;
            dz = interior % 2 == 0 ? -ring : ring;
        } else {
            dx = ring;
            dz = index - (6 * ring - 1) - ring;
        }
        var distribution = placement.distribution();
        var chunk = distribution.getPotentialStructureChunk(placementState.getLevelSeed(),
                origin.x + dx * distribution.spacing(), origin.z + dz * distribution.spacing());
        return new Candidate(chunk, placement);
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
