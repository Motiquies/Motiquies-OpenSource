/*
 * First-party Motiquies Android low-memory mixin (recovered from our own QA JAR;
 * see ../../../../../../../PROVENANCE.md). Target: WorldEdit's BlockState.
 */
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

/**
 * Reuses the canonical BlockState table instead of allocating a new state
 * when WorldEdit transitions a property, reducing memory churn on Android.
 */
@Mixin(
   value = {BlockState.class},
   remap = false
)
public abstract class WorldEditTransitionMixin {
   @Shadow
   @Final
   private Map values;

   /** Canonical state table captured from the original {@code populate} call. */
   @Unique
   private Map motiquies$canonicalStates;

   @Shadow
   private Map withValue(Property property, Object value) {
      throw new AssertionError();
   }

   /**
    * Store the canonical map passed by WorldEdit, then skip the original
    * populate implementation that would rebuild per-state maps.
    */
   @Inject(
      method = {"populate(Ljava/util/Map;)V"},
      at = {@At("HEAD")},
      cancellable = true,
      remap = false
   )
   private void motiquies$storeCanonicalStates(Map canonicalStates, CallbackInfo callback) {
      this.motiquies$canonicalStates = canonicalStates;
      callback.cancel();
   }

   /**
    * Look up the state transition in the canonical table first. If the
    * property is not present or already has the requested value, return the
    * current state unchanged.
    */
   @Inject(
      method = {"with(Lcom/sk89q/worldedit/registry/state/Property;Ljava/lang/Object;)Lcom/sk89q/worldedit/world/block/BlockState;"},
      at = {@At("HEAD")},
      cancellable = true,
      remap = false
   )
   private void motiquies$findTransition(Property property, Object value,
         CallbackInfoReturnable<BlockState> callback) {
      if (this.motiquies$canonicalStates != null) {
         BlockState self = (BlockState) (Object) this;
         if (property != null && value != null && this.values.containsKey(property)
               && !Objects.equals(this.values.get(property), value)) {
            BlockState transitioned = (BlockState) this.withValue(property, value);
            callback.setReturnValue((BlockState) this.motiquies$canonicalStates.getOrDefault(transitioned, self));
         } else {
            callback.setReturnValue(self);
         }
      }
   }
}
