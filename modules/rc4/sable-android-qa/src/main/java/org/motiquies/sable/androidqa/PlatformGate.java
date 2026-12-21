/*
 * First-party Motiquies Sable Android QA wrapper (recovered from our own
 * published QA JAR; see ../../../../PROVENANCE.md). Sable and Rapier remain
 * external, under their own terms.
 */
package org.motiquies.sable.androidqa;

import java.util.List;
import java.util.Set;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/**
 * Mixin config plugin that activates the Sable Rapier loader replacement only
 * on Android under a Zalith-family launcher whose private cache contains the
 * extracted native library. The whole integration can be disabled with
 * {@code -Dmotiquies.sable.android.disabled=true}.
 */
public final class PlatformGate implements IMixinConfigPlugin {
   private boolean enabled;

   public void onLoad(String mixinPackage) {
      this.enabled = !Boolean.getBoolean("motiquies.sable.android.disabled")
            && NativeLibrary.enabled(
                  System.getProperty("os.version", ""),
                  System.getenv("POJAV_RENDERER"),
                  System.getProperty("java.library.path", ""),
                  System.getProperty("java.io.tmpdir", ""));
   }

   public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
      return this.enabled;
   }

   public String getRefMapperConfig() {
      return null;
   }

   public void acceptTargets(Set<String> myTargets, Set<String> otherTargets) {
   }

   public List<String> getMixins() {
      return List.of();
   }

   public void preApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
   }

   public void postApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
   }
}
