package moe.yuchan.motiquies.wilderness.compat.minor;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.monster.EnderMan;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(EnderMan.class)
abstract class EndermanTeleportMixin {
    @Unique
    private static final TagKey<Block> motiquies$blockedLanding = TagKey.create(Registries.BLOCK,
            ResourceLocation.withDefaultNamespace("enderman_does_not_teleport_to"));

    @Inject(method = "teleport(DDD)Z", at = @At("HEAD"), cancellable = true)
    private void motiquies$keepPassengersOnVehicle(double x, double y, double z, CallbackInfoReturnable<Boolean> result) {
        if (((EnderMan) (Object) this).isPassenger()) {
            result.setReturnValue(false);
        }
    }

    @WrapOperation(method = "teleport(DDD)Z", at = @At(value = "INVOKE", ordinal = 1,
            target = "Lnet/minecraft/world/level/block/state/BlockState;blocksMotion()Z"))
    private boolean motiquies$skipBlockedLanding(BlockState support, Operation<Boolean> original) {
        return original.call(support) && !support.is(motiquies$blockedLanding);
    }

    @ModifyExpressionValue(method = "hurt", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/damagesource/DamageSource;is(Lnet/minecraft/tags/TagKey;)Z"))
    private boolean motiquies$onlyDodgeProjectilesOnFoot(boolean projectile) {
        return projectile && !((EnderMan) (Object) this).isPassenger();
    }
}
