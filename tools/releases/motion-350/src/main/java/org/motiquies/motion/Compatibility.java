package org.motiquies.motion;

import java.util.List;
import java.util.Set;
import net.neoforged.fml.loading.LoadingModList;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

public final class Compatibility implements IMixinConfigPlugin {
    private boolean active;

    @Override
    public void onLoad(String name) {
        try {
            var loaded = LoadingModList.get();
            active = loaded != null && Support.supported(id -> {
                var file = loaded.getModFileById(id);
                if (file == null) return null;
                for (var mod : file.getMods()) {
                    if (id.equals(mod.getModId())) return mod.getVersion().toString();
                }
                return null;
            });
        } catch (RuntimeException | LinkageError e) {
            active = false;
        }
        if (!active) System.getLogger("MotiquiesMotion").log(System.Logger.Level.WARNING,
            "Untested client dependencies. Disabled motion preview hooks.");
    }
    @Override public boolean shouldApplyMixin(String target, String mixin) { return active; }
    @Override public String getRefMapperConfig() { return null; }
    @Override public void acceptTargets(Set<String> mine, Set<String> others) {}
    @Override public List<String> getMixins() { return null; }
    @Override public void preApply(String target, ClassNode node, String mixin, IMixinInfo info) {}
    @Override public void postApply(String target, ClassNode node, String mixin, IMixinInfo info) {}
}
