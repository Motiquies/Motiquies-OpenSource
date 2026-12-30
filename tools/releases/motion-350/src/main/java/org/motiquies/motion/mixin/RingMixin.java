package org.motiquies.motion.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.world.entity.LivingEntity;
import org.motiquies.motion.Options;
import org.motiquies.motion.RadarPass;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(targets = "io.redspace.ironsspellbooks.item.curios.CurioBaseItem", remap = false)
abstract class RingMixin {
    @WrapMethod(method = "isEquippedBy", require = 0)
    private boolean motiquies$checkWornRing(LivingEntity player, Operation<Boolean> original) {
        RadarPass pass = RadarPass.forPlayer(player);
        if (pass == null) return original.call(player);
        if (pass.has(this)) {
            if (Options.MEASURE) Options.hits++;
            return pass.value();
        }
        // The spelling of InvisibiltyRing here is the actual 3.16.3 class name.
        if (!getClass().getName().equals("io.redspace.ironsspellbooks.item.curios.InvisibiltyRing"))
            return original.call(player);
        return pass.remember(this, original.call(player));
    }
}
