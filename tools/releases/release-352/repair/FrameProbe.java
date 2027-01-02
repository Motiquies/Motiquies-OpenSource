package org.motiquies.retry;

import java.nio.file.*;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.*;
import net.minecraft.client.multiplayer.ClientLevel;
import net.neoforged.fml.ModList;

/** Link the exact built class to headless shell stubs. No simulator or mock class enters a shipped JAR. */
public final class FrameProbe {
    private static final Path ROOT = Path.of(".").toAbsolutePath().normalize();
    private static final Path PREF = ROOT.resolve("config/motiquies-auto-update.txt");
    private static final Path DIR = ROOT.resolve(".motiquies-update");
    private static void check(boolean ok, String key) { if (!ok) throw new AssertionError(key); }
    private static String current;
    private static final Minecraft MC = new Minecraft();
    private static final AtomicReference<String> result = new AtomicReference<>("");
    private static final Consumer<String> delivered = value -> check(result.compareAndSet("", value), "repeated callback");
    private static ManualReview review;

    private static void send(int count, boolean enabled) {
        for (int i = 0; i < count; i++) review.frame(MC, enabled, () -> true, delivered);
    }
    private static void pauseCheck() throws Exception {
        check(Files.exists(DIR.resolve("hold")) && current.equals(Files.readString(DIR.resolve("current"))), "early release");
        check(ModList.fetches == 0 && MC.queue.isEmpty() && result.get().isEmpty(), "early attempt");
        check(MC.screen.resized == 0, "layout changed before proof");
    }
    public static void main(String[] args) throws Exception {
        check(Files.readString(ROOT.resolve("qa-only")).equals("mqs-offline-352"), "isolated only");
        if (args[0].equals("non-windows")) System.setProperty("os.name", "Linux");
        current = Files.readString(DIR.resolve("current"));
        review = new ManualReview(ROOT);
        ModList.loaded.putAll(ManualInstall.core());
        MC.screen = new TitleScreen();
        Files.writeString(PREF, "off\n");
        send(140, false);
        pauseCheck();
        check("off\n".equals(Files.readString(PREF)), "changed preference");
        Files.writeString(PREF, "on\n");
        MC.ready = false;
        send(100, true);
        MC.ready = true;
        send(44, true);
        pauseCheck();
        MC.screen = new Screen();
        send(10, true);
        MC.screen = new TitleScreen();
        send(44, true);
        pauseCheck();
        MC.cover = new Overlay();
        send(5, true);
        MC.cover = null;
        send(44, true);
        pauseCheck();
        MC.level = new ClientLevel();
        send(30, true);
        MC.level = null;
        send(44, true);
        pauseCheck();
        send(1, true);
        check(ModList.fetches == ManualInstall.CORE_COUNT, "wrong starting frame");
        send(1000, true);
        Runnable callback = MC.queue.poll(30, TimeUnit.SECONDS);
        check(callback != null, "background verification missing");
        check(MC.screen.resized == 0, "layout changed before main thread");
        callback.run();
        send(500, true);
        check(ModList.fetches == ManualInstall.CORE_COUNT && MC.queue.isEmpty(), "restarted after repair");
        check(result.get().equals("RECOVERED"), result.get());
        check(MC.screen.resized == 1, "stale badge or repeated refresh");
        check(!Files.exists(DIR.resolve("hold")) && !review.checking(), "did not finish");
        check(Files.readString(DIR.resolve("current")).equals(ManualInstall.VERSION + "\n"), "wrong version");
        System.out.println("RECOVERED " + ManualInstall.VERSION + " 45 stable frames, no repeated startup, off/on");
    }
}
