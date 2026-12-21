package org.motiquies.androiddh.embedded;

import java.util.List;
import java.util.Set;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

public final class PlatformGate implements IMixinConfigPlugin {
   private boolean enabled;

   public void onLoad(String var1) {
      String var2 = System.getProperty("os.version", "");
      if (var2.startsWith("Android-")) {
         this.enabled = AndroidNativeZstd.enabled(var2, System.getenv("POJAV_RENDERER"), System.getProperty("java.library.path", ""), System.getProperty("java.io.tmpdir", ""), Boolean.getBoolean("motiquies.dh.android.zstd.disabled"));
      }
   }

   public String getRefMapperConfig() {
      return null;
   }

   public boolean shouldApplyMixin(String var1, String var2) {
      return this.enabled;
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
