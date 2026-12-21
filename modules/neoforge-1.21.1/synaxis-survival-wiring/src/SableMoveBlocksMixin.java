package org.motiquies.synaxiswiring.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import dev.ryanhcode.sable.api.SubLevelAssemblyHelper;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import org.motiquies.synaxiswiring.WireAssembly;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(value = SubLevelAssemblyHelper.class, remap = false)
abstract class SableMoveBlocksMixin {
    @WrapMethod(method = "moveBlocks")
    private static void motiquies$moveWires(ServerLevel level, SubLevelAssemblyHelper.AssemblyTransform transform,
                                             Iterable<BlockPos> blocks, Operation<Void> original) {
        var movement = WireAssembly.capture(level, transform, blocks);
        original.call(level, transform, movement.blocks());
        movement.restore();
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-survival-wiring
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-survival-wiring/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
