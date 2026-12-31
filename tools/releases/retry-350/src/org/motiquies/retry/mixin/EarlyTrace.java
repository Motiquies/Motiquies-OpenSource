package org.motiquies.retry.mixin;

import java.util.List;
import java.util.Set;
import net.neoforged.fml.loading.FMLPaths;
import org.motiquies.retry.Checkpoints;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/** Observe as early as a regular mod can. No service provider, transformed launcher or update locator. */
public final class EarlyTrace implements IMixinConfigPlugin {
    @Override public void onLoad(String where) {
        try {
            if (net.neoforged.fml.loading.FMLEnvironment.dist.isClient())
                Checkpoints.early(FMLPaths.GAMEDIR.get());
        } catch (RuntimeException|LinkageError ignore) { /* the client constructor will try once more */ }
    }
    @Override public String getRefMapperConfig() { return null; }
    @Override public boolean shouldApplyMixin(String target,String mixin) { return true; }
    @Override public void acceptTargets(Set<String> targets,Set<String> rest) {}
    @Override public List<String> getMixins() { return null; }
    @Override public void preApply(String target,ClassNode node,String mixin,IMixinInfo info) {}
    @Override public void postApply(String target,ClassNode node,String mixin,IMixinInfo info) {}
}
