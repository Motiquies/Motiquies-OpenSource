package org.motiquies.legacy350;

import java.io.IOException;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.file.*;
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.GameShuttingDownEvent;
import static java.nio.file.LinkOption.NOFOLLOW_LINKS;
import static java.nio.file.StandardOpenOption.*;

/** Standalone helper for the stock 3.5.0 client. An installed recovery mod always takes precedence. */
@Mod(value="motiquies_legacy350", dist=Dist.CLIENT)
public final class Legacy350Client {
    private static final System.Logger LOG = System.getLogger("Motiquies Legacy 350");
    private final Path root = FMLPaths.GAMEDIR.get();
    private FileChannel lease;
    private volatile FileLock token;
    private ManualReview review;
    private boolean enabled, finished;
    private long nextPoll;

    public Legacy350Client() {
        try {
            if (ModList.get().isLoaded("motiquies_retry") || !ModList.get().isLoaded("motiquies_menus")
                    || !ManualInstall.eligible(root)) return;
            review = new ManualReview(root);
            NeoForge.EVENT_BUS.addListener(this::frame);
            NeoForge.EVENT_BUS.addListener(this::close);
        } catch (RuntimeException ex) {
            LOG.log(System.Logger.Level.INFO, "Skipped historical rollback check");
        }
    }

    private void frame(RenderFrameEvent.Post event) {
        if (finished || review == null) return;
        long now = System.nanoTime();
        if (now >= nextPoll) {
            nextPoll = now + 1_000_000_000L;
            boolean on = ManualInstall.enabled(root);
            if (enabled != on) review.reset();
            enabled = on;
            if (enabled && lease == null && !acquire()) {
                finished = true;
                return;
            }
        }
        review.frame(Minecraft.getInstance(), enabled, this::sessionOwned, result -> {
            LOG.log(System.Logger.Level.INFO, "Historical rollback check: " + result);
            if ("RECOVERED".equals(result)) finished = true;
        });
    }

    private boolean acquire() {
        Path lock = root.resolve(".motiquies-update/support-session.lock");
        try {
            if (!ManualInstall.eligible(root)
                    || !(Files.notExists(lock, NOFOLLOW_LINKS) || Files.isRegularFile(lock, NOFOLLOW_LINKS)))
                return false;
            lease = FileChannel.open(lock, CREATE, WRITE, NOFOLLOW_LINKS);
            token = lease.tryLock();
            return sessionOwned();
        } catch (IOException | RuntimeException ex) {
            return false;
        }
    }
    private boolean sessionOwned() {
        FileLock current = token;
        return current != null && current.isValid();
    }
    private void close(GameShuttingDownEvent event) {
        token = null;
        if (lease != null) try { lease.close(); } catch (IOException ignored) {}
    }
}
