package com.bmt.waypointfire.mixin;

import com.bmt.waypointfire.CompatGameRules;
import com.mojang.serialization.DynamicLike;
import net.minecraft.world.level.GameRules;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(GameRules.class)
public abstract class GameRulesLoadProbeMixin {
    @Inject(method = "<init>(Lcom/mojang/serialization/DynamicLike;)V", at = @At("TAIL"))
    private void waypointFire$captureLoad(DynamicLike<?> source, CallbackInfo callback) {
        CompatGameRules.captureLoad((GameRules) (Object) this, source);
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/waypoint-fire-equivalence--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/waypoint-fire-equivalence--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
