package moe.yuchan.motiquies.wilderness.compat.terra;

import java.util.List;
import java.util.Set;
import net.neoforged.fml.loading.FMLLoader;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

public final class TerraMixinSelector implements IMixinConfigPlugin {
    @Override
    public boolean shouldApplyMixin(String targetName, String mixinName) {
        return FMLLoader.getLoadingModList() != null
                && FMLLoader.getLoadingModList().getModFileById("terrablender") != null;
    }

    @Override public void onLoad(String mixinPackage) {}
    @Override public String getRefMapperConfig() { return null; }
    @Override public void acceptTargets(Set<String> current, Set<String> other) {}
    @Override public List<String> getMixins() { return null; }
    @Override public void preApply(String targetName, ClassNode target, String mixinName, IMixinInfo mixin) {}
    @Override public void postApply(String targetName, ClassNode target, String mixinName, IMixinInfo mixin) {}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
