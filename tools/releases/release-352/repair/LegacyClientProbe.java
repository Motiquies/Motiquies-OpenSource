package org.motiquies.legacy350;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.channels.FileChannel;
import java.util.concurrent.TimeUnit;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.TitleScreen;
import net.neoforged.fml.ModList;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.event.GameShuttingDownEvent;

/** Exercise the helper entrypoint, its actual event subscriptions and session lease. */
public final class LegacyClientProbe {
    private static final Path ROOT = Path.of(".").toAbsolutePath().normalize();
    private static final Path PREF = ROOT.resolve("config/motiquies-auto-update.txt");
    private static final Path DIR = ROOT.resolve(".motiquies-update");
    private static void check(boolean ok, String key) { if (!ok) throw new AssertionError(key); }

    @SuppressWarnings("unchecked")
    private static void fire(int listener, Object event) {
        ((Consumer<Object>) IEventBus.EVENTS.get(listener)).accept(event);
    }

    public static void main(String[] args) throws Exception {
        check(Files.readString(ROOT.resolve("qa-only")).equals("mqs-offline-352"), "isolated only");
        var mc = Minecraft.getInstance();
        mc.screen = new TitleScreen();
        var event = new RenderFrameEvent.Post();
        var closed = new GameShuttingDownEvent();
        new Legacy350Client(); // no menus
        check(IEventBus.EVENTS.isEmpty(), "no menu mod");
        ModList.loaded.putAll(ManualInstall.core());
        ModList.loaded.put("motiquies_retry", "1.0.0");
        new Legacy350Client();
        check(IEventBus.EVENTS.isEmpty(), "duplicate recovery mod");
        ModList.loaded.remove("motiquies_retry");
        Files.writeString(PREF, "off\n");
        new Legacy350Client();
        check(IEventBus.EVENTS.size() == 2, "event listeners");
        for (int i = 0; i < 150; i++) fire(0, event);
        Path lease = DIR.resolve("support-session.lock");
        check(Files.notExists(lease) && ModList.fetches == 0 && Files.exists(DIR.resolve("hold")), "disabled");
        Files.writeString(PREF, "on\n");
        Thread.sleep(1100);
        for (int i = 0; i < 44; i++) fire(0, event);
        check(Files.exists(lease) && ModList.fetches == 0 && Files.exists(DIR.resolve("hold")), "early start");
        new Legacy350Client();
        check(IEventBus.EVENTS.size() == 4, "second launch");
        for (int i = 0; i < 100; i++) fire(2, event);
        check(ModList.fetches == 0, "session overlap");
        fire(0, event);
        Runnable done = mc.queue.poll(30, TimeUnit.SECONDS);
        check(done != null, "missing result");
        done.run();
        for (int i = 0; i < 100; i++) fire(0, event);
        check(ModList.fetches == 25 && mc.queue.isEmpty(), "duplicate check");
        check(mc.screen.resized == 1, "unrefreshed old menu");
        check(Files.notExists(DIR.resolve("hold")) && Files.readString(DIR.resolve("current")).equals("3.5.0\n"), "state");
        fire(1, closed);
        fire(3, closed);
        try (var channel = FileChannel.open(lease, java.nio.file.StandardOpenOption.WRITE);
             var lock = channel.tryLock()) {
            check(lock != null, "lock leaked");
        }
        System.out.println("RECOVERED 3.5.0 actual helper, no overlap, other mod skip, off/on, release lease");
    }
}
