package moe.yuchan.motiquies.wilderness.compat.minor;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ChorusFruitItem;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(ChorusFruitItem.class)
abstract class ChorusFruitDirectionMixin {
    @WrapOperation(method = "finishUsingItem", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/entity/LivingEntity;randomTeleport(DDDZ)Z"))
    private boolean motiquies$drawSuccessfulTeleport(LivingEntity eater, double x, double y, double z,
                                                      boolean particles, Operation<Boolean> original) {
        if (!particles || !(eater.level() instanceof ServerLevel level)) {
            return original.call(eater, x, y, z, particles);
        }
        Vec3 from = eater.position();
        boolean moved = original.call(eater, x, y, z, false);
        if (moved) {
            Vec3 to = eater.position();
            Vec3 direction = to.subtract(from).normalize();
            int steps = Math.max(1, Math.min(16, (int) Math.ceil(from.distanceTo(to) * 1.5)));
            for (int step = 0; step < steps; step++) {
                Vec3 point = from.lerp(to, (step + 0.5) / steps);
                level.sendParticles(ParticleTypes.REVERSE_PORTAL, point.x, point.y + 0.65, point.z,
                        0, direction.x, direction.y, direction.z, 0.11);
            }
        }
        return moved;
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
