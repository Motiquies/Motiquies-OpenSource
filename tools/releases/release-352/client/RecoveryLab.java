package lab352;

import java.io.IOException;
import java.nio.file.*;
import java.util.List;
import java.util.Locale;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.options.OptionsScreen;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.common.NeoForge;
import org.lwjgl.glfw.GLFW;
import static java.nio.file.StandardOpenOption.*;

/** Read-only observer plus one options/back UI round trip. No world, player, login or network. */
@Mod("mq352_recovery_fixture")
public final class RecoveryLab {
    final Path out = Path.of("../shots");
    final Path dir = Path.of(".motiquies-update");
    final String version;
    final long begin = System.nanoTime();
    long firstTitle;
    int frames, after, firstClean;
    int optionsFrames, returnedFrames;
    boolean optionsRequested, returning;
    TitleScreen original;
    boolean done, checked;
    String previous = "";

    @SuppressWarnings("removal")
    public RecoveryLab() throws IOException {
        version = Files.readString(Path.of(".recovery-test-target")).strip();
        if (!List.of("3.5.0", "3.5.2").contains(version) || !Files.isDirectory(out)
                || !"offline".equals(Files.readString(Path.of(".offline-ui-lab")).strip())
                || !System.getSecurityManager().getClass().getName().equals("localqa.LocalOnly"))
            throw new IllegalStateException("Offline test discipline");
        log("LOADED version=" + version + " fake identity, local only");
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGHEST, this::render);
    }
    private void log(String message) {
        try {
            Files.writeString(out.resolve("audit.log"), String.format(Locale.ROOT, "%.3f ", elapsed()) + message + "\n",
                    CREATE, APPEND);
        } catch (IOException ex) { throw new IllegalStateException("Unable to log", ex); }
    }
    private double elapsed() { return (System.nanoTime()-begin)*1e-9; }
    private void finish(Minecraft mc, String message) {
        if (!done) {
            done = true;
            log(message);
            mc.stop();
        }
    }
    private void capture(Minecraft mc, String label) throws Exception {
        try (var image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
            image.writeToFile(out.resolve(label + ".png"));
        }
    }
    private void checkMods() throws Exception {
        var mods = ModList.get();
        int matched = 0;
        for (String row : Files.readAllLines(Path.of(".expected-core.tsv"))) {
            String[] fields = row.split("\t");
            String value = mods.getModContainerById(fields[0])
                    .map(m -> m.getModInfo().getVersion().toString()).orElse("-");
            log("CORE " + fields[0] + "=" + value + " wanted=" + fields[1]);
            if (value.equals(fields[1])) matched++;
        }
        boolean legacy = version.equals("3.5.0");
        int count = legacy ? 25 : 27;
        if (matched != count || mods.isLoaded("motiquies_retry") == legacy
                || mods.isLoaded("motiquies_legacy350") != legacy
                || mods.isLoaded("jadeliquid") == legacy) throw new AssertionError("MODS");
        for (var m : mods.getMods()) {
            String jar = m.getOwningFile().getFile().getFilePath().toString().replace('\\', '/');
            if (jar.contains("/.motiquies-update/") || jar.startsWith(".motiquies-update/"))
                throw new AssertionError("Stage file loaded");
        }
        log("CORE_OK " + matched + " loaded=" + mods.size() + " stageMods=0");
    }
    private Button checkButtons(TitleScreen screen, boolean expectIssue) {
        var issues = List.of("更新异常", "Update issue");
        var retries = List.of("重新尝试自动更新", "Retry auto-update");
        Button options = null;
        int alerts = 0, shortcuts = 0;
        for (var child : screen.children()) {
            if (!(child instanceof Button btn) || !btn.visible) continue;
            var msg = btn.getMessage();
            if (issues.contains(msg.getString())) alerts++;
            if (retries.contains(msg.getString())) shortcuts++;
            if (msg.getContents() instanceof TranslatableContents tc && tc.getKey().equals("menu.options")) {
                if (!btn.active || options != null) throw new AssertionError("Invalid Options button");
                options = btn;
            }
        }
        log("WIDGETS issues=" + alerts + " shortcuts=" + shortcuts + " options=" + (options != null));
        if (alerts != (expectIssue ? 1 : 0) || shortcuts != 0 || options == null)
            throw new AssertionError("Unexpected menu after historical recovery");
        return options;
    }
    private void render(RenderFrameEvent.Post event) {
        if (done) return;
        Minecraft mc = Minecraft.getInstance();
        try {
            long window = mc.getWindow().getWindow();
            if (GLFW.glfwGetWindowAttrib(window, GLFW.GLFW_VISIBLE) != 0) {
                GLFW.glfwHideWindow(window);
                finish(mc, "FAILED visible");
                return;
            }
            if (mc.level != null || mc.player != null || mc.getConnection() != null) {
                finish(mc, "FAILED not isolated");
                return;
            }
            if (elapsed() > 400) { finish(mc, "FAILED timeout"); return; }
            String screen = mc.screen == null ? "-" : mc.screen.getClass().getName();
            if (!screen.equals(previous)) {
                log("SCREEN " + screen + " stable=" + frames);
                previous = screen;
            }
            if (screen.contains("RecoveryScreen")) {
                capture(mc, "recovery-page");
                finish(mc, "FAILED obsolete prompt");
                return;
            }
            if (optionsRequested && !returning) {
                if (!(mc.screen instanceof OptionsScreen settings)) throw new AssertionError("Options did not open");
                if (++optionsFrames == 30) {
                    capture(mc, "options");
                    returning = true;
                    settings.onClose();
                }
                return;
            }
            if (!(mc.screen instanceof TitleScreen) || mc.getOverlay() != null || !mc.isGameLoadFinished()) {
                frames = 0;
                return;
            }
            if (!checked) {
                checkMods();
                checked = true;
                original = (TitleScreen) mc.screen;
            }
            if (mc.screen != original) throw new AssertionError("Swapped original TitleScreen");
            frames++;
            boolean held = Files.exists(dir.resolve("hold"));
            if (frames == 1) firstTitle = System.nanoTime();
            if (frames == 1 || frames == 44 || frames == 45 || (held && frames % 120 == 0)) {
                log("TITLE frame=" + frames + " hold=" + held + " current=" + Files.readString(dir.resolve("current")).strip());
                if (frames == 44) {
                    capture(mc, "before");
                    checkButtons(original, true);
                }
            }
            if (held) {
                if ((System.nanoTime()-firstTitle)*1e-9 > 65) finish(mc, "FAILED hold retained");
                return;
            }
            if (frames < 45 || !version.equals(Files.readString(dir.resolve("current")).strip())) {
                finish(mc, "FAILED early release or version mismatch");
                return;
            }
            if (returning) {
                if (++returnedFrames == 60) {
                    capture(mc, "returned");
                    checkButtons(original, false);
                    finish(mc, "PASS " + version + " retiredAt=" + firstClean + " postFrames=" + after
                            + " returnedFrames=" + returnedFrames);
                }
                return;
            }
            if (++after == 1) {
                firstClean = frames;
                log("RETIRED frame=" + frames);
            }
            if (after >= 100) {
                capture(mc, "after");
                optionsRequested = true;
                checkButtons(original, false).onPress();
            }
        } catch (Throwable ex) {
            ex.printStackTrace(System.err);
            finish(mc, "FAILED " + ex.getClass().getName());
        }
    }
}
