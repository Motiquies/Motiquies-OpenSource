package org.motiquies.motion;

import java.io.IOException;
import java.nio.file.*;
import java.util.Properties;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLPaths;

@Mod(value = "motiquies_motion", dist = Dist.CLIENT)
public final class Options {
    private static final Path FILE = FMLPaths.CONFIGDIR.get().resolve("motiquies-motion.properties");
    private static final System.Logger LOG = System.getLogger("MotiquiesMotion");
    public static volatile boolean map = true;
    // Count only in the isolated benchmark. Each field has one writer.
    public static final boolean MEASURE = Boolean.getBoolean("motiquies.motion.count");
    public static volatile long split, saves, hits, ruleHits, ruleMisses, tested, rejected;
    public static volatile boolean idle = true;
    public static volatile boolean radar = true;
    public static volatile boolean rules = true;
    public static volatile boolean workbench = false;

    static {
        if (Files.isRegularFile(FILE)) {
            Properties settings = new Properties();
            try (var stream = Files.newInputStream(FILE)) {
                settings.load(stream);
                map = Boolean.parseBoolean(settings.getProperty("splitMapSave", "true"));
                idle = Boolean.parseBoolean(settings.getProperty("idleService", "true"));
                radar = Boolean.parseBoolean(settings.getProperty("scanEquipment", "true"));
                rules = Boolean.parseBoolean(settings.getProperty("reuseRules", "true"));
                workbench = Boolean.parseBoolean(settings.getProperty("workbenchView", "false"));
            } catch (IOException | IllegalArgumentException error) {
                LOG.log(System.Logger.Level.WARNING, "Cannot read motion options", error);
            }
        }
    }

    public static synchronized void save() {
        var settings = new Properties();
        settings.setProperty("splitMapSave", Boolean.toString(map));
        settings.setProperty("idleService", Boolean.toString(idle));
        settings.setProperty("scanEquipment", Boolean.toString(radar));
        settings.setProperty("reuseRules", Boolean.toString(rules));
        settings.setProperty("workbenchView", Boolean.toString(workbench));
        try {
            Path tmp = Files.createTempFile(FILE.getParent(), ".motiquies-motion-", ".tmp");
            try {
                try (var stream = Files.newOutputStream(tmp)) {
                    settings.store(stream, "Motiquies motion options");
                }
                try {
                    Files.move(tmp, FILE, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
                } catch (AtomicMoveNotSupportedException e) {
                    Files.move(tmp, FILE, StandardCopyOption.REPLACE_EXISTING);
                }
            } finally {
                Files.deleteIfExists(tmp);
            }
        } catch (IOException error) {
            LOG.log(System.Logger.Level.WARNING, "Cannot persist motion options", error);
        }
    }
}
