/*
 * First-party Motiquies Android DH compatibility wrapper (recovered from our
 * own published QA JAR; see ../../../../../../PROVENANCE.md).
 */
package org.motiquies.androiddh.fade;

import java.util.List;
import java.util.Set;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/**
 * Enables Krypton/GL4ES fade workarounds only on Android using
 * {@code libng_gl4es.so}. Each of the three mixins has its own opt-out system
 * property, defaulting to enabled.
 */
public final class KryptonFadeGate implements IMixinConfigPlugin {
   static boolean enabled(String osVersion, String glLibrary, boolean propertyEnabled) {
      return propertyEnabled && osVersion.startsWith("Android-") && glLibrary != null
            && (glLibrary.equals("libng_gl4es.so") || glLibrary.endsWith("/libng_gl4es.so"));
   }

   public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
      String property;
      if (mixinClassName.endsWith("DhVanillaFadeMixin")) {
         property = "motiquies.android.dhVanillaFadeWorkaround";
      } else if (mixinClassName.endsWith("DhScreenQuadMixin")) {
         property = "motiquies.android.dhQuadWorkaround";
      } else {
         property = "motiquies.android.kryptonSamplerWorkaround";
      }

      return enabled(
            System.getProperty("os.version", ""),
            System.getProperty("org.lwjgl.opengl.libname"),
            Boolean.parseBoolean(System.getProperty(property, "true")));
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
