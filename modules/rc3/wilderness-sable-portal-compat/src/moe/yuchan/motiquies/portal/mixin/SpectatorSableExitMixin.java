package moe.yuchan.motiquies.portal.mixin;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import java.util.Optional;
import moe.yuchan.motiquies.portal.MovingPortalLookup;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.NetherPortalBlock;
import net.minecraft.world.level.border.WorldBorder;
import net.minecraft.world.level.portal.DimensionTransition;
import net.minecraft.world.level.portal.PortalForcer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(NetherPortalBlock.class)
abstract class SpectatorSableExitMixin {
    @WrapOperation(method = "getExitPortal", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/portal/PortalForcer;findClosestPortalPosition(Lnet/minecraft/core/BlockPos;ZLnet/minecraft/world/level/border/WorldBorder;)Ljava/util/Optional;"))
    private Optional<BlockPos> motiquies$checkLoadedVessels(PortalForcer forcer, BlockPos target, boolean toNether,
            WorldBorder border, Operation<Optional<BlockPos>> original, @Local(argsOnly = true) ServerLevel level,
            @Local(argsOnly = true) Entity traveler) {
        var stationary = original.call(forcer, target, toNether, border);
        if (stationary.isPresent() || !traveler.isSpectator()) return stationary;
        return MovingPortalLookup.find(level, target, toNether, border);
    }

    @ModifyReturnValue(method = "getExitPortal", at = @At("RETURN"))
    private DimensionTransition motiquies$usePhysicalExit(DimensionTransition transition,
            @Local(argsOnly = true) Entity traveler, @Local(argsOnly = true) WorldBorder border) {
        return transition == null || !traveler.isSpectator() ? transition : MovingPortalLookup.projectExit(transition, border);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/wilderness-sable-portal-compat
 * Purpose, provenance and license terms: see modules/rc3/wilderness-sable-portal-compat/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
