package org.motiquies.menus;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.logging.LogUtils;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Options;
import net.neoforged.neoforge.client.extensions.IKeyMappingExtension;
import net.neoforged.neoforge.client.settings.KeyModifier;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;

import static java.nio.file.LinkOption.NOFOLLOW_LINKS;
import static java.nio.file.StandardOpenOption.*;

final class ClientControls {
    private ClientControls() {}

    static void apply(Options options, Path root) {
        Path state = root.resolve(".motiquies-update");
        Path receipt = state.resolve("controls-351.tsv");
        try {
            if (Files.notExists(state, NOFOLLOW_LINKS)) Files.createDirectory(state);
            if (!Files.isDirectory(state, NOFOLLOW_LINKS) || !Files.notExists(receipt, NOFOLLOW_LINKS)
                || !Files.notExists(state.resolve("hold"), NOFOLLOW_LINKS)) return;
            var old = new LinkedHashMap<String,String>();
            var keys = new LinkedHashMap<String,KeyMapping>();
            for (KeyMapping map : options.keyMappings) {
                String name = map.getName();
                var binding = (IKeyMappingExtension)(Object)map;
                var modifier = binding.getKeyModifier();
                String key = map.saveString() + (modifier == KeyModifier.NONE ? "" : ":" + modifier);
                if (keys.putIfAbsent(name, map) == null) old.put(name, key);
                else old.put(name, "ambiguous");
            }
            var patch = ControlPlan.changes(old);
            var history = new StringBuilder("mapping\tbefore\tafter\n");
            var resolved = new LinkedHashMap<KeyMapping,InputConstants.Key>();
            for (var change : patch.entrySet()) {
                String id = change.getKey();
                var proposed = InputConstants.getKey(change.getValue());
                if (InputConstants.UNKNOWN.equals(proposed)) throw new IllegalStateException("unknown key");
                resolved.put(keys.get(id), proposed);
                history.append(id).append('\t').append(old.get(id)).append('\t').append(change.getValue()).append('\n');
            }
            // Claim exactly once, including no-op profiles. A subsequent deliberate rebind must stick.
            Files.writeString(receipt, history.toString(), CREATE_NEW, WRITE, NOFOLLOW_LINKS);
            if (resolved.isEmpty()) return;
            resolved.forEach(KeyMapping::setKey);
            KeyMapping.resetMapping();
            options.save();
            LogUtils.getLogger().info("Motiquies 3.5.1 migrated {} default bindings", resolved.size());
        } catch (IOException | RuntimeException ex) {
            LogUtils.getLogger().warn("Unable to migrate Motiquies controls ({})", ex.getClass().getSimpleName());
        }
    }
}
