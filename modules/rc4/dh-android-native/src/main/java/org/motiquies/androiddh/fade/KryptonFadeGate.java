package org.motiquies.androiddh.fade;

import java.util.List;
import java.util.Set;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

public final class KryptonFadeGate implements IMixinConfigPlugin {
   static boolean enabled(String var0, String var1, boolean var2) {
      return var2 && var0.startsWith("Android-") && var1 != null && (var1.equals("libng_gl4es.so") || var1.endsWith("/libng_gl4es.so"));
   }

   public boolean shouldApplyMixin(String var1, String var2) {
      String var3;
      if (var2.endsWith("DhVanillaFadeMixin")) {
         var3 = "motiquies.android.dhVanillaFadeWorkaround";
      } else if (var2.endsWith("DhScreenQuadMixin")) {
         var3 = "motiquies.android.dhQuadWorkaround";
      } else {
         var3 = "motiquies.android.kryptonSamplerWorkaround";
      }

      return enabled(System.getProperty("os.version", ""), System.getProperty("org.lwjgl.opengl.libname"), Boolean.parseBoolean(System.getProperty(var3, "true")));
   }

   public void onLoad(String var1) {
   }

   public String getRefMapperConfig() {
      return null;
   }

   public void acceptTargets(Set var1, Set var2) {
   }

   public List getMixins() {
      return List.of();
   }

   public void preApply(String var1, ClassNode var2, String var3, IMixinInfo var4) {
   }

   public void postApply(String var1, ClassNode var2, String var3, IMixinInfo var4) {
   }
}
