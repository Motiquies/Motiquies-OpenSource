package org.motiquies.retry;

import java.io.IOException;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.TitleScreen;
import net.neoforged.fml.ModList;

/** Gate a single file check behind a stable title screen. No render-thread hashing or network work. */
final class ManualReview {
    private final Path root;
    private boolean candidate, attempted, working;
    private int frames;
    private volatile boolean active;

    ManualReview(Path game) {
        root = game;
        candidate = ManualInstall.eligible(root);
    }
    boolean checking() { return candidate && (!attempted || working); }
    void reset() {
        active = false;
        frames = 0;
        if (!working) attempted = false;
    }
    void frame(Minecraft mc, boolean enabled, BooleanSupplier owner, Consumer<String> done) {
        if (!candidate || attempted && !working) return;
        boolean stable = enabled && mc.level == null && mc.screen instanceof TitleScreen
                && mc.getOverlay() == null && mc.isGameLoadFinished();
        if (!stable) { reset(); return; }
        if (working || ++frames < 45) return;
        var title = (TitleScreen) mc.screen;
        attempted = true;
        var loaded = new LinkedHashMap<String, String>();
        try {
            if (!owner.getAsBoolean()) { done.accept("OVERLAP"); return; }
            for (String id : ManualInstall.core().keySet()) {
                loaded.put(id, ModList.get().getModContainerById(id)
                        .map(m -> m.getModInfo().getVersion().toString()).orElse(""));
            }
        } catch (IOException | RuntimeException ex) {
            done.accept("CORE");
            return;
        }
        active = working = true;
        Thread worker = new Thread(() -> {
            String result = ManualInstall.reconcile(root, loaded, () -> active && owner.getAsBoolean());
            mc.tell(() -> {
                working = false;
                boolean recovered = "RECOVERED".equals(result);
                if (recovered) candidate = false;
                else if (!active || "DISABLED".equals(result)) reset();
                done.accept(result);
                // The menu captures its badge and action once during Init.Post. Rebuild this instance
                // once on the render thread after the retry controller has retired its stale fault.
                if (recovered && active && mc.screen == title && mc.level == null
                        && mc.getOverlay() == null && mc.isGameLoadFinished()) {
                    title.resize(mc, title.width, title.height);
                }
            });
        }, "Motiquies manual installation verification");
        worker.setDaemon(true);
        worker.setPriority(Thread.MIN_PRIORITY);
        worker.start();
    }
}
