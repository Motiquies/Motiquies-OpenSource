package moe.motiquies.spellguard.mixin;

import moe.motiquies.spellguard.SpellTicks;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.objectweb.asm.Opcodes;

/**
 * Change only the ownership of C6C's two field accesses. Its listener retains
 * all original hit, target, item, mana, event, cost and casting checks.
 */
@Mixin(targets = "org.huahua.pr.Content.TriggerSpell", remap = false)
public abstract class SpellTickMixin {
    @Redirect(method = "OnEntityHurt(Lnet/neoforged/neoforge/event/entity/living/LivingDamageEvent$Post;)V",
        at = @At(value = "FIELD", target = "Lorg/huahua/pr/Content/TriggerSpell;lastCastTime:J", opcode = Opcodes.GETSTATIC),
        require = 1, allow = 1, remap = false)
    private static long motiquies$readCasterTick(LivingDamageEvent.Post hit) {
        return SpellTicks.read(hit);
    }

    @Redirect(method = "OnEntityHurt(Lnet/neoforged/neoforge/event/entity/living/LivingDamageEvent$Post;)V",
        at = @At(value = "FIELD", target = "Lorg/huahua/pr/Content/TriggerSpell;lastCastTime:J", opcode = Opcodes.PUTSTATIC),
        require = 1, allow = 1, remap = false)
    private static void motiquies$setCasterTick(long tick, LivingDamageEvent.Post hit) {
        SpellTicks.write(tick, hit);
    }
}
