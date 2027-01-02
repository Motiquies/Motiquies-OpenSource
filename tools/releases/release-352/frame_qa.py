"""Compile minimal headless event stubs solely into disposable test directories."""
from manual import REPAIR, CURRENT

STUBS = {
    "net.minecraft.client.multiplayer.ClientLevel": "public final class ClientLevel {}",
    "net.minecraft.client.gui.screens.Screen": """
public class Screen {
    public int width = 560, height = 360, resized;
    public void resize(net.minecraft.client.Minecraft mc, int w, int h) {
        if (mc.screen != this || mc.level != null || mc.getOverlay() != null ||
                w != width || h != height) throw new AssertionError("illegal layout refresh");
        resized++;
    }
}""",
    "net.minecraft.client.gui.screens.TitleScreen": "public final class TitleScreen extends Screen {}",
    "net.minecraft.client.gui.screens.Overlay": "public final class Overlay {}",
    "net.minecraft.client.Minecraft": """
import net.minecraft.client.gui.screens.*;
import java.util.concurrent.*;
public final class Minecraft {
    private static final Minecraft INSTANCE = new Minecraft();
    public static Minecraft getInstance() { return INSTANCE; }
    public net.minecraft.client.multiplayer.ClientLevel level;
    public Screen screen;
    public boolean ready = true;
    public Overlay cover;
    public final BlockingQueue<Runnable> queue = new LinkedBlockingQueue<>();
    public boolean isGameLoadFinished() { return ready; }
    public Overlay getOverlay() { return cover; }
    public void tell(Runnable run) { queue.add(run); }
}""",
    "org.apache.maven.artifact.versioning.ArtifactVersion": "public interface ArtifactVersion {}",
    "net.neoforged.neoforgespi.language.IModInfo": """
public interface IModInfo {
    org.apache.maven.artifact.versioning.ArtifactVersion getVersion();
}""",
    "net.neoforged.fml.ModContainer": """
import net.neoforged.neoforgespi.language.IModInfo;
import org.apache.maven.artifact.versioning.ArtifactVersion;
public final class ModContainer {
    private final String version;
    ModContainer(String version) { this.version = version; }
    public IModInfo getModInfo() {
        return () -> new ArtifactVersion() {
            public String toString() { return version; }
        };
    }
}""",
    "net.neoforged.fml.ModList": """
import java.util.*;
public final class ModList {
    public static final Map<String, String> loaded = new HashMap<>();
    public static int fetches;
    private static final ModList instance = new ModList();
    public static ModList get() { return instance; }
    public boolean isLoaded(String id) { return loaded.containsKey(id); }
    public Optional<ModContainer> getModContainerById(String id) {
        fetches++;
        return Optional.ofNullable(loaded.get(id)).map(ModContainer::new);
    }
}""",
    "net.neoforged.fml.loading.FMLPaths": """
public enum FMLPaths {
    GAMEDIR;
    public java.nio.file.Path get() { return java.nio.file.Path.of(".").toAbsolutePath().normalize(); }
}""",
    "net.neoforged.bus.api.IEventBus": """
import java.util.*;
import java.util.function.Consumer;
public interface IEventBus {
    List<Consumer<?>> EVENTS = new ArrayList<>();
    default void addListener(Consumer<?> event) { EVENTS.add(event); }
}""",
    "net.neoforged.neoforge.common.NeoForge": """
import net.neoforged.bus.api.IEventBus;
public final class NeoForge {
    public static final IEventBus EVENT_BUS = new IEventBus() {};
}""",
    "net.neoforged.neoforge.client.event.RenderFrameEvent":
        "public class RenderFrameEvent { public static final class Post extends RenderFrameEvent {} }",
    "net.neoforged.neoforge.event.GameShuttingDownEvent": "public final class GameShuttingDownEvent {}",
}


def sources(dest, package):
    files = []
    for name, body in STUBS.items():
        owner, _, simple = name.rpartition(".")
        path = dest / (simple + ".java")
        path.write_text("package " + owner + ";\n" + body + "\n", "utf8", newline="\n")
        files.append(path)
    path = dest / "FrameProbe.java"
    probe = (REPAIR / path.name).read_text("utf-8").replace("package " + CURRENT + ";", "package " + package + ";")
    path.write_text(probe, "utf8", newline="\n")
    files.append(path)
    return files
