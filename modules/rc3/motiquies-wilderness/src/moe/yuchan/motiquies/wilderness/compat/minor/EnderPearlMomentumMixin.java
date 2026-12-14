package moe.yuchan.motiquies.wilderness.compat.minor;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.ThrownEnderpearl;
import net.minecraft.world.level.portal.DimensionTransition;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(ThrownEnderpearl.class)
abstract class EnderPearlMomentumMixin {
    @WrapOperation(method = "onHit", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/entity/Entity;changeDimension(Lnet/minecraft/world/level/portal/DimensionTransition;)Lnet/minecraft/world/entity/Entity;"))
    private Entity motiquies$stopMomentumAfterTeleport(Entity owner, DimensionTransition transition,
            Operation<Entity> changeDimension) {
        Entity moved = changeDimension.call(owner, transition);
        if (moved instanceof ServerPlayer player) {
            // 1.21.1's same-dimension player path does not read the transition velocity.
            player.setDeltaMovement(Vec3.ZERO);
            player.connection.send(new ClientboundSetEntityMotionPacket(player));
        }
        return moved;
    }
}
