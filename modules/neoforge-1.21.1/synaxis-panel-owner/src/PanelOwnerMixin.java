package org.motiquies.synaxiscompat.mixin;

import com.verr1.synaxis.foundation.command.CommandContext;
import com.verr1.synaxis.foundation.permission.Permissions;
import com.verr1.synaxis.foundation.state.StateKey;
import dev.ryanhcode.sable.Sable;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.motiquies.synaxiscompat.PanelOwnerCompat;
import org.joml.Vector3d;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = Permissions.class, remap = false)
abstract class PanelOwnerMixin {
    @Inject(method = "isCreativeOrOp", at = @At("RETURN"), cancellable = true)
    private static void allowCheckedOwner(CommandContext context, StateKey<?> key, CallbackInfoReturnable<Boolean> ci) {
        if (ci.getReturnValueZ()) return;
        var player = context.player();
        var target = context.blockEntity();
        if (context.containerId() < 0 || !player.getAbilities().mayBuild || player.isSpectator()) return;
        if (!(target instanceof BlockEntity block) || !(block.getLevel() instanceof ServerLevel level)) return;
        if (player.level() != level) return;
        if (!target.canPlayerUse(player) || !target.isOpenUiContainer(player, context.containerId())) return;
        var data = block.getPersistentData();
        if (!data.hasUUID(PanelOwnerCompat.OWNER_KEY) || !player.getUUID().equals(data.getUUID(PanelOwnerCompat.OWNER_KEY))) return;

        BlockPos position = block.getBlockPos();
        var sublevel = Sable.HELPER.getContaining(level, position);
        if (sublevel != null) {
            var point = new Vector3d(position.getX() + 0.5, position.getY() + 0.5, position.getZ() + 0.5);
            sublevel.logicalPose().transformPosition(point);
            if (!point.isFinite()) return;
            position = BlockPos.containing(point.x, point.y, point.z);
        }
        if (level.mayInteract(player, position)) ci.setReturnValue(true);
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-panel-owner
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-panel-owner/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
