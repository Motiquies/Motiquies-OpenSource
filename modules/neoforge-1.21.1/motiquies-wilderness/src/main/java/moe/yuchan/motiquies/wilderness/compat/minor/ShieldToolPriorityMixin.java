package moe.yuchan.motiquies.wilderness.compat.minor;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.HoeItem;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.common.ItemAbility;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin({HoeItem.class, ShovelItem.class})
abstract class ShieldToolPriorityMixin {
    @WrapOperation(method = "useOn", at = @At(value = "INVOKE", target =
            "Lnet/minecraft/world/level/block/state/BlockState;getToolModifiedState(Lnet/minecraft/world/item/context/UseOnContext;Lnet/neoforged/neoforge/common/ItemAbility;Z)Lnet/minecraft/world/level/block/state/BlockState;"))
    private BlockState motiquies$deferTillingAndPathMaking(BlockState state, UseOnContext context,
            ItemAbility action, boolean simulate, Operation<BlockState> original) {
        if ((action == ItemAbilities.HOE_TILL || action == ItemAbilities.SHOVEL_FLATTEN)
                && context.getHand() == InteractionHand.MAIN_HAND && hasAvailableOffhandShield(context)) {
            // PASS through the vanilla item sequence so ordinary offhand use and protection hooks still run.
            return null;
        }
        return original.call(state, context, action, simulate);
    }

    private static boolean hasAvailableOffhandShield(UseOnContext context) {
        Player player = context.getPlayer();
        return player != null && player.getOffhandItem().is(Items.SHIELD) && !player.isSecondaryUseActive()
                && !player.getCooldowns().isOnCooldown(Items.SHIELD)
                && BuiltInRegistries.ITEM.getKey(context.getItemInHand().getItem()).getNamespace()
                        .equals(ResourceLocation.DEFAULT_NAMESPACE);
    }
}
