/*
 * First-party Motiquies Android DH compatibility wrapper (recovered from our
 * own published QA JAR; see ../../../../../../PROVENANCE.md). Distant Horizons
 * and zstd-jni remain external, under their own terms.
 */
package org.motiquies.androiddh.embedded;

import java.util.List;
import java.util.Set;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/**
 * Enables the embedded Zstd loader replacement only on Android when the
 * launcher exposes a private app cache and the renderer is present. The whole
 * integration can be turned off with
 * {@code -Dmotiquies.dh.android.zstd.disabled=true}.
 */
public final class PlatformGate implements IMixinConfigPlugin {
   private boolean enabled;

   public void onLoad(String mixinPackage) {
      String osVersion = System.getProperty("os.version", "");
      if (osVersion.startsWith("Android-")) {
         this.enabled = AndroidNativeZstd.enabled(
               osVersion,
               System.getenv("POJAV_RENDERER"),
               System.getProperty("java.library.path", ""),
               System.getProperty("java.io.tmpdir", ""),
               Boolean.getBoolean("motiquies.dh.android.zstd.disabled"));
      }
   }

   public String getRefMapperConfig() {
      return null;
   }

   public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
      return this.enabled;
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
