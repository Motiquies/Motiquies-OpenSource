/*
 * First-party Motiquies Android compatibility wrapper (recovered from our own
 * published QA JAR; see ../../../../../../PROVENANCE.md). Distant Horizons and
 * WorldEdit are referenced only through their public APIs/Mixin targets.
 */
package org.motiquies.android.lowmemory;

import java.lang.System.Logger.Level;
import java.util.List;
import java.util.Set;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/**
 * Enables the Android low-memory mixin set only on Android with a small Java
 * heap. Each mixin can also be switched off independently through its system
 * property (the property is read at mixin selection time, defaulting to on).
 */
public final class LowMemoryGate implements IMixinConfigPlugin {
   private static final long MAX_HEAP_BYTES = 3758096384L; // 3584 MiB

   static boolean enabled(String osVersion, long maxHeapBytes, boolean propertyEnabled) {
      return propertyEnabled && osVersion.startsWith("Android-")
            && maxHeapBytes > 0L && maxHeapBytes <= MAX_HEAP_BYTES;
   }

   public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
      // WorldEdit's compact-state path has its own opt-out; both DH and
      // WorldEdit default to enabled when the platform/heap gate passes.
      String property = mixinClassName.endsWith(".WorldEditTransitionMixin")
            ? "motiquies.android.compactWorldEditStates"
            : "motiquies.android.limitLocalDhGeneration";
      long heapBytes = Runtime.getRuntime().maxMemory();
      boolean active = enabled(System.getProperty("os.version", ""), heapBytes,
            Boolean.parseBoolean(System.getProperty(property, "true")));
      if (active) {
         System.getLogger("MotiquiesAndroidLowMemory").log(Level.INFO,
               "Enabled {0} with {1} MiB heap", new Object[]{property, heapBytes >> 20});
      }

      return active;
   }

   public void onLoad(String mixinPackage) {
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
