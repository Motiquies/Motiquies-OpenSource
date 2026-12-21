package moe.yuchan.motiquies.wilderness.compat.portals;

import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.ServerPlayerGameMode;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Portal;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Slice;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ServerPlayerGameMode.class)
abstract class SpectatorPortalUseMixin {
    @Inject(method = "useItemOn", at = @At(value = "RETURN", ordinal = 1), cancellable = true,
            slice = @Slice(from = @At(value = "INVOKE", target =
                    "Lnet/minecraft/world/level/block/state/BlockState;getMenuProvider(Lnet/minecraft/world/level/Level;Lnet/minecraft/core/BlockPos;)Lnet/minecraft/world/MenuProvider;"),
                    to = @At(value = "NEW", target = "net/minecraft/world/item/context/UseOnContext")))
    private void motiquies$useSpectatorPortal(ServerPlayer player, Level level, ItemStack stack, InteractionHand hand,
            BlockHitResult hit, CallbackInfoReturnable<InteractionResult> response,
            @Local PlayerInteractEvent.RightClickBlock interaction) {
        if (hand != InteractionHand.MAIN_HAND || !player.isSpectator() || !player.isAlive()
                || interaction.getUseBlock() == TriState.FALSE || !(level instanceof ServerLevel serverLevel)) {
            return;
        }

        // The vanilla packet handler and right-click protection event already accepted this hit.
        var block = level.getBlockState(hit.getBlockPos()).getBlock();
        if (block != Blocks.NETHER_PORTAL && block != Blocks.END_PORTAL && block != Blocks.END_GATEWAY) {
            return;
        }

        var transition = ((Portal) block).getPortalDestination(serverLevel, player, hit.getBlockPos());
        if (transition == null || !serverLevel.getServer().isLevelEnabled(transition.newLevel())
                || (serverLevel != transition.newLevel() && !player.canChangeDimensions(serverLevel, transition.newLevel()))) {
            player.displayClientMessage(Component.translatable("message.motiquies_wilderness.spectator_cannot_teleport")
                    .withStyle(ChatFormatting.RED), true);
        } else if (player.changeDimension(transition) != null && player.getCamera() != player) {
            player.setCamera(player);
        }
        response.setReturnValue(InteractionResult.CONSUME);
    }
}
