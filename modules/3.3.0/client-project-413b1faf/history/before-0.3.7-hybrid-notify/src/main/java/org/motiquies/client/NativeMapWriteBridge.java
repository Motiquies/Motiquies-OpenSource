package org.motiquies.client;

import com.mapsyncer.client.ClientSyncSession;
import com.mapsyncer.client.XaeroMapDataHandler;
import com.mapsyncer.network.payload.ChunkMapData;
import java.nio.file.Path;
import java.util.Objects;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import net.minecraft.client.Minecraft;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import xaero.map.MapProcessor;
import xaero.map.region.MapRegion;
import xaero.map.task.MapRunnerTask;

/** Serializes MapSyncer's original source commit and native handoff, without changing its JAR. */
public final class NativeMapWriteBridge {
    private static final Logger LOG = LogManager.getLogger();
    private static final ConcurrentHashMap<ChunkMapData, NativeMapReloadQueue.Context> TAGS = new ConcurrentHashMap<>();
    private static final ConcurrentLinkedQueue<Write> PENDING = new ConcurrentLinkedQueue<>();
    private static final Set<Write> LIVE = ConcurrentHashMap.newKeySet();
    private NativeMapWriteBridge() {}

    /** The original submit is on the client thread, before a potentially delayed IO worker starts. */
    public static void capture(ChunkMapData chunk) {
        var context = NativeMapReloadBridge.captureContext();
        if (context != null) TAGS.put(chunk, context);
    }

    /** Redirected only from the original dedicated IO lambda. Never waits on render/network. */
    public static XaeroMapDataHandler.RegionWriteResult write(ChunkMapData chunk, Path serverDir, int worldId,
                                                             boolean integratedHost, String selectedMultiworld) {
        if (!Thread.currentThread().getName().equals("mapsyncer-sync-io") || Minecraft.getInstance().isSameThread()) {
            throw new IllegalStateException("Native source commit may only wait on the original MapSyncer IO worker");
        }
        var context = TAGS.remove(chunk);
        if (context == null || !valid(context)) return null;
        Write work = new Write(context, chunk, serverDir, worldId, integratedHost, selectedMultiworld);
        LIVE.add(work);
        // Close the race where logout cancels LIVE just before this IO worker adds itself.
        if (!valid(context)) { work.request.cancel(); LIVE.remove(work); return null; }
        PENDING.add(work);
        try {
            return work.request.future().get(120, TimeUnit.SECONDS);
        } catch (InterruptedException interrupted) {
            work.request.cancel();
            Thread.currentThread().interrupt();
            return null;
        } catch (TimeoutException timeout) {
            work.request.cancel();
            throw new IllegalStateException("Native map source commit did not become ready within 120 seconds", timeout);
        } catch (ExecutionException failure) {
            Throwable cause = failure.getCause();
            if (cause instanceof RuntimeException runtime) throw runtime;
            if (cause instanceof Error error) throw error;
            throw new IllegalStateException("Native map source commit failed", cause);
        } finally {
            LIVE.remove(work);
        }
    }

    private static boolean valid(NativeMapReloadQueue.Context expected) {
        return expected.sameSession(NativeMapReloadBridge.activeContext())
                && ClientSyncSession.get().generation() == expected.generation();
    }

    static void cancelStale() {
        for (Write work : LIVE) if (!valid(work.context)) work.request.cancel();
        TAGS.entrySet().removeIf(entry -> !valid(entry.getValue()));
    }
    static void cancelAll() {
        for (Write work : LIVE) work.request.cancel();
        PENDING.clear();
        TAGS.clear();
    }
    static MapRunnerTask nextTask() {
        for (Write work; (work = PENDING.poll()) != null;) {
            if (work.request.future().isDone()) continue;
            if (!valid(work.context)) { work.request.cancel(); continue; }
            return new CommitTask(work);
        }
        return null;
    }

    private static final class Write {
        final NativeMapReloadQueue.Context context;
        final ChunkMapData chunk;
        final Path serverDir;
        final int worldId;
        final boolean integratedHost;
        final String selectedMultiworld;
        final NativeMapWriteRequest<XaeroMapDataHandler.RegionWriteResult> request = new NativeMapWriteRequest<>();
        NativeMapReloadQueue.Context retained;
        Object preparedIdentity;
        Write(NativeMapReloadQueue.Context context, ChunkMapData chunk, Path serverDir, int worldId,
              boolean integratedHost, String selectedMultiworld) {
            this.context = context; this.chunk = chunk; this.serverDir = serverDir; this.worldId = worldId;
            this.integratedHost = integratedHost; this.selectedMultiworld = selectedMultiworld;
        }
        NativeMapReloadQueue.Key key() { return new NativeMapReloadQueue.Key(chunk.regionX, chunk.regionZ, chunk.caveLayer); }
    }

    private static final class CommitTask extends MapRunnerTask {
        private final Write work;
        CommitTask(Write work) { this.work = work; }
        @Override
        public void run(MapProcessor processor) {
            boolean finished = false;
            try {
                finished = work.request.attempt(() -> processor != null && processor.getMapWorld() != null,
                        () -> (processor == null || processor == work.context.processor()) && valid(work.context), () -> {
                            CommitAccess access = new CommitAccess(processor, work);
                            var outcome = NativeMapCommit.attempt(access);
                            if (!outcome.deferred() && outcome.receipt() != null) {
                                LOG.info("Motiquies native source commit complete: {},{} layer={} handoff={}",
                                        work.chunk.regionX, work.chunk.regionZ, work.chunk.caveLayer, access.handling);
                            }
                            return outcome;
                        });
            } finally {
                boolean done = finished || work.request.future().isDone();
                Minecraft.getInstance().execute(() -> {
                    try {
                        if (!done && valid(work.context) && !work.request.future().isDone()) PENDING.add(work);
                        else if (!done) work.request.cancel();
                        if (done && work.retained != null && work.context.sameSession(NativeMapReloadBridge.activeContext())) {
                            NativeMapReloadBridge.retainCompleted(work.retained, work.key(), work.preparedIdentity);
                        }
                    } finally { NativeMapReloadBridge.nativeTaskFinished(); }
                });
            }
        }
    }

    private static final class CommitAccess implements NativeMapCommit.Access<XaeroMapDataHandler.RegionWriteResult> {
        private final MapProcessor processor;
        private final Write work;
        private MapRegion existing;
        private NativeMapReloadQueue.Context target;
        private String handling = "disk-only";
        CommitAccess(MapProcessor processor, Write work) { this.processor = processor; this.work = work; }
        public void pauseRender() { processor.pushRenderPause(true, true); }
        public void resumeRender() { processor.popRenderPause(true, true); }
        public NativeMapReloadQueue.Region existingRegion() {
            Path dimensionPath = work.serverDir.resolve(work.chunk.dimension).toAbsolutePath().normalize();
            for (var dimension : processor.getMapWorld().getDimensionsList()) {
                Path folder = dimension.getMainFolderPath();
                if (folder == null || !folder.toAbsolutePath().normalize().equals(dimensionPath)) continue;
                // Do not create a pixel object for a far/global disk-only region.
                existing = dimension.getLayeredMapRegions().getLeaf(work.chunk.caveLayer, work.chunk.regionX, work.chunk.regionZ);
                if (existing == null || (work.selectedMultiworld != null && !Objects.equals(existing.getMwId(), work.selectedMultiworld))) return null;
                handling = "existing-memory";
                target = new NativeMapReloadQueue.Context(work.context.connection(), processor, dimension, existing.getMwId(), work.context.generation());
                return NativeMapReloadBridge.existingAccess(processor, target, existing).find(work.key());
            }
            return null;
        }
        public XaeroMapDataHandler.RegionWriteResult commitSource() {
            if (!valid(work.context) || work.request.future().isDone()) return null;
            // This is the ORIGINAL writer, now on the same native boundary as the following clear/load.
            return XaeroMapDataHandler.writeChunkData(work.chunk, work.serverDir, work.worldId, work.integratedHost, work.selectedMultiworld);
        }
        public boolean affectsRegion(XaeroMapDataHandler.RegionWriteResult receipt) {
            Path actual = receipt.mwDir().toAbsolutePath().normalize();
            Path nativeFolder = processor.getMapSaveLoad().getMWSubFolder(existing.getWorldId(), existing.getDimId(), existing.getMwId());
            boolean affects = actual.equals(nativeFolder.toAbsolutePath().normalize());
            if (!affects) handling = "other-map-disk-only";
            return affects;
        }
        public boolean currentView() {
            boolean current = target.sameMap(NativeMapReloadBridge.activeContext())
                    && processor.getMapWorld().getCurrentDimension() == target.dimension()
                    && Objects.equals(processor.getCurrentMWId(), target.multiworld());
            handling = current ? "active-cleared-main-handoff" : "inactive-clear-retain";
            return current;
        }
        public void retainDirtyRegion() {
            currentView();
            work.retained = target;
            work.preparedIdentity = existing;
        }
    }
}
