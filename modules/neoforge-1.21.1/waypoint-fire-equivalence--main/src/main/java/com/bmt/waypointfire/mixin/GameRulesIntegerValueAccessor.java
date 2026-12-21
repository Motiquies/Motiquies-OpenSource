package com.bmt.waypointfire.mixin;

import java.util.function.BiConsumer;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.GameRules;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(GameRules.IntegerValue.class)
public interface GameRulesIntegerValueAccessor {
    @Invoker("create")
    static GameRules.Type<GameRules.IntegerValue> waypointFire$create(
        int defaultValue,
        int minimum,
        int maximum,
        BiConsumer<MinecraftServer, GameRules.IntegerValue> callback
    ) {
        throw new AssertionError();
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/waypoint-fire-equivalence--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/waypoint-fire-equivalence--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
