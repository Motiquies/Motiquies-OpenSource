package moe.yuchan.motiquies.wilderness.compat.minor;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.AbstractSkeleton;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin({Zombie.class, AbstractSkeleton.class})
abstract class SunProtectionEnchantmentsMixin {
    @WrapOperation(method = "aiStep", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/item/ItemStack;setDamageValue(I)V"))
    private void motiquies$applyDurabilityEnchantments(ItemStack helmet, int damage, Operation<Void> original) {
        int before = helmet.getDamageValue();
        if (damage > before && ((Mob) (Object) this).level() instanceof ServerLevel level) {
            damage = before + EnchantmentHelper.processDurabilityChange(level, helmet, damage - before);
        }
        original.call(helmet, damage);
    }
}
