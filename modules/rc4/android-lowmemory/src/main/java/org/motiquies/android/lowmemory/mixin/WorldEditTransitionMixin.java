package org.motiquies.android.lowmemory.mixin;

import com.sk89q.worldedit.registry.state.Property;
import com.sk89q.worldedit.world.block.BlockState;
import java.util.Map;
import java.util.Objects;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(
   value = {BlockState.class},
   remap = false
)
public abstract class WorldEditTransitionMixin {
   @Shadow
   @Final
   private Map values;
   @Unique
   private Map motiquies$canonicalStates;

   @Shadow
   private Map withValue(Property var1, Object var2) {
      throw new AssertionError();
   }

   @Inject(
      method = {"populate(Ljava/util/Map;)V"},
      at = {@At("HEAD")},
      cancellable = true,
      remap = false
   )
   private void motiquies$storeCanonicalStates(Map var1, CallbackInfo var2) {
      this.motiquies$canonicalStates = var1;
      var2.cancel();
   }

   @Inject(
      method = {"with(Lcom/sk89q/worldedit/registry/state/Property;Ljava/lang/Object;)Lcom/sk89q/worldedit/world/block/BlockState;"},
      at = {@At("HEAD")},
      cancellable = true,
      remap = false
   )
   private void motiquies$findTransition(Property var1, Object var2, CallbackInfoReturnable var3) {
      if (this.motiquies$canonicalStates != null) {
         BlockState var4 = (BlockState) (Object) this;
         if (var1 != null && var2 != null && this.values.containsKey(var1) && !Objects.equals(this.values.get(var1), var2)) {
            var3.setReturnValue((BlockState)this.motiquies$canonicalStates.getOrDefault(this.withValue(var1, var2), var4));
         } else {
            var3.setReturnValue(var4);
         }
      }
   }
}
