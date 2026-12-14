package moe.motiquies.teleport.mixin;
import io.redspace.ironsspellbooks.api.magic.MagicData;
import io.redspace.ironsspellbooks.api.spells.CastSource;
import io.redspace.ironsspellbooks.capabilities.magic.TargetEntityCastData;
import io.redspace.ironsspellbooks.spells.ender.TeleportSpell;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=TeleportSpell.class, remap=false)
abstract class TeleportMixin {
    @Inject(method="onCast", at=@At("HEAD"), require=1, remap=false)
    private void motiquies$dropStaleTarget(Level level,int rank,LivingEntity caster,
            CastSource source,MagicData data,CallbackInfo ci) {
        // Use the spell's own no-target raycast, validation and resource accounting.
        if (caster instanceof ServerPlayer && data.getAdditionalCastData() instanceof TargetEntityCastData) {
            data.resetAdditionalCastData();
        }
    }
}
