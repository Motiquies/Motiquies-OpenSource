package moe.yuchan.motiquies.wilderness.compat.minor;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.monster.Shulker;
import net.minecraft.world.level.block.Block;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(Shulker.class)
abstract class ShulkerTeleportMixin {
    @Unique
    private static final TagKey<Block> motiquies$blockedAttachment = TagKey.create(Registries.BLOCK,
            ResourceLocation.withDefaultNamespace("shulker_does_not_teleport_to"));

    @WrapOperation(method = "teleportSomewhere", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/entity/monster/Shulker;findAttachableSurface(Lnet/minecraft/core/BlockPos;)Lnet/minecraft/core/Direction;"))
    private Direction motiquies$skipBlockedAttachment(Shulker shulker, BlockPos destination, Operation<Direction> original) {
        Direction surface = original.call(shulker, destination);
        if (surface != null && shulker.level().getBlockState(destination.relative(surface)).is(motiquies$blockedAttachment)) {
            return null;
        }
        return surface;
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
