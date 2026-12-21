package moe.yuchan.motiquies.wilderness.compat.minor;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import org.objectweb.asm.Opcodes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(Mob.class)
abstract class PersistentMobIdleTimeMixin {
    @WrapOperation(method = "checkDespawn", at = @At(value = "FIELD", opcode = Opcodes.PUTFIELD, ordinal = 1,
            target = "Lnet/minecraft/world/entity/Mob;noActionTime:I"))
    private void motiquies$preserveIdleTimeWhileDistant(Mob mob, int value, Operation<Void> original) {
        int distance = mob.getType().getCategory().getNoDespawnDistance();
        Player nearest = mob.level().getNearestPlayer(mob, distance);
        if (nearest != null && nearest.distanceToSqr(mob) < (double) distance * distance) {
            original.call(mob, value);
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
