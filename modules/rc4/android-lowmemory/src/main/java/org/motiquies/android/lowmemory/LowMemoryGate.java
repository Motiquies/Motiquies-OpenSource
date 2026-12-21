package org.motiquies.android.lowmemory;

import java.lang.System.Logger.Level;
import java.util.List;
import java.util.Set;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

public final class LowMemoryGate implements IMixinConfigPlugin {
   private static final long MAX_HEAP_BYTES = 3758096384L;

   static boolean enabled(String var0, long var1, boolean var3) {
      return var3 && var0.startsWith("Android-") && var1 > 0L && var1 <= 3758096384L;
   }

   public boolean shouldApplyMixin(String var1, String var2) {
      String var3 = var2.endsWith(".WorldEditTransitionMixin") ? "motiquies.android.compactWorldEditStates" : "motiquies.android.limitLocalDhGeneration";
      long var4 = Runtime.getRuntime().maxMemory();
      boolean var6 = enabled(System.getProperty("os.version", ""), var4, Boolean.parseBoolean(System.getProperty(var3, "true")));
      if (var6) {
         System.getLogger("MotiquiesAndroidLowMemory").log(Level.INFO, "Enabled {0} with {1} MiB heap", new Object[]{var3, var4 >> 20});
      }

      return var6;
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
