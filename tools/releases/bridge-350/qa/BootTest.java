package org.motiquies.update;
import java.nio.file.*;
public final class BootTest {
    public static void main(String[] args) throws Exception {
        qa.Isolated.setup(args[1],args[2]);
        Path root=Path.of(args[0]).toRealPath();
        if (!Files.isRegularFile(root.resolve("qa-only"))) throw new IllegalArgumentException("not a test instance");
        Boot.run(root);
    }
}
