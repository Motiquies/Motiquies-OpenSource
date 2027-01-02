"""Lightweight isolated Java callback checks. No game launch or real NeoForge configuration."""
from pathlib import Path
import tempfile
import json
import os
from zipfile import ZipFile

from inputs import LOCK, ROOT, JADE, PREFIX, Inputs, command, digest, require, sha


REPORT = 'PASS 5 alpha values x 12 cases including canceled, failed, external write and pose cleanup'

STUBS = {
    'com.mojang.blaze3d.vertex.PoseStack': """
public final class PoseStack {
    public int depth = 0;
    public void pushPose() { depth++; }
    public void popPose() { if (--depth < 0) throw new AssertionError("pose underflow"); }
    public void translate(float x, float y, float z) {}
    public void scale(float x, float y, float z) {}
}""",
    'net.minecraft.client.gui.GuiGraphics': """
import com.mojang.blaze3d.vertex.PoseStack;
public final class GuiGraphics {
    private final PoseStack pose = new PoseStack();
    public PoseStack pose() { return pose; }
}""",
    'snownee.jade.api.ui.IBoxElement': """
public interface IBoxElement {}""",
    'net.neoforged.neoforge.common.ModConfigSpec': """
public final class ModConfigSpec {
    public static final class BooleanValue {
        private boolean enabled;
        public Object get() { return enabled; }
        public void set(boolean value) { enabled = value; }
    }
}""",
    'com.zfwear.jadeliquid.JadeLiquidConfig': """
import net.neoforged.neoforge.common.ModConfigSpec;
public final class JadeLiquidConfig {
    public static final ModConfigSpec.BooleanValue ENABLED = new ModConfigSpec.BooleanValue();
}""",
    'com.zfwear.jadeliquid.client.ThemeHook': """
public final class ThemeHook { public static void ensureStyles() {} }""",
    'snownee.jade.overlay.OverlayRenderer': """
public final class OverlayRenderer { public static float alpha; }""",
    'net.minecraft.client.gui.screens.Screen': """
public class Screen {}""",
    'net.minecraft.client.Minecraft': """
import net.minecraft.client.gui.screens.Screen;
public final class Minecraft {
    public final Screen screen = new Screen();
    public static Minecraft getInstance() { return new Minecraft(); }
}""",
    'com.mojang.logging.LogUtils': """
public final class LogUtils {
    public static org.slf4j.Logger getLogger() { return org.slf4j.helpers.NOPLogger.NOP_LOGGER; }
}""",
}


def probe(paths: Inputs, package: Path, reviewed_addon: Path):
    require(digest(reviewed_addon) == LOCK['jadeliquid']['sha256'], 'Use only the audited add-on')
    with ZipFile(package) as source:
        jade = source.read(PREFIX + JADE)
        require(sha(jade) == LOCK['jadeliquid']['jade_sha256'], 'Use only the audited base mod')
    with tempfile.TemporaryDirectory(dir=ROOT, prefix='_alpha-') as test:
        cwd = Path(test)
        peer = cwd / 'Jade.jar'
        peer.write_bytes(jade)
        javap = paths.jdk / ("javap.exe" if os.name == "nt" else "javap")
        renderer = command([javap, "-J-Xmx80m", "-p", "-c", "-classpath", peer,
                            "snownee.jade.overlay.OverlayRenderer"], cwd).replace("\r", "")
        target = "snownee/jade/impl/ui/BoxElement.render:(Lnet/minecraft/client/gui/GuiGraphics;FFFF)V"
        render = renderer.partition("void renderOverlay(")[2].partition("\n\n")[0]
        require(render.count(target) == 1, 'The top-level Jade draw site has changed')
        with ZipFile(reviewed_addon) as z:
            mixins = json.loads(z.read("jadeliquid.mixins.json"))
            require("JadeOverlayMixin" in mixins["client"], "Missing overlay hook")
            hook = z.read(mixins["package"].replace(".", "/") + "/JadeOverlayMixin.class")
            require(all(marker in hook for marker in (b"renderOverlay", b"WrapOperation", b"drawCurrent",
                    b"Lsnownee/jade/impl/ui/BoxElement;render(Lnet/minecraft/client/gui/GuiGraphics;FFFF)V")),
                    "Unexpected overlay hook")
        files = []
        for cls, code in STUBS.items():
            pkg, _, name = cls.rpartition('.')
            f = cwd / (name + '.java')
            f.write_text('package ' + pkg + ';\n' + code.strip() + '\n', 'utf8', newline='\n')
            files.append(f)
        classes = cwd / 'classes'
        delta = [reviewed_addon, peer]
        paths.verify(build=True)
        paths.compile([*files, ROOT / 'jadeqa/AlphaProbe.java'], classes, delta, sdk=True)
        cp = [classes, *delta, *paths.sdk_files]
        result = paths.run_java(cp, 'org.motiquies.qa.AlphaProbe', [], cwd)
        require(REPORT in result.splitlines(), 'Missing alpha callback evidence')
        return REPORT
