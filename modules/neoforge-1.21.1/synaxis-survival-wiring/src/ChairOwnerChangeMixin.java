package org.motiquies.synaxiswiring.mixin;

import com.verr1.synaxis.content.blocks.controlchair.ControlChairBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.motiquies.synaxiswiring.ChairAccess;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.UUID;

@Mixin(targets = "org.motiquies.synaxiscompat.PanelOwnerCompat", remap = false)
abstract class ChairOwnerChangeMixin {
    @Inject(method = "setOwner", at = @At("HEAD"))
    private static void motiquies$clearOldGrantList(BlockEntity block, UUID owner, CallbackInfo callback) {
        if (block instanceof ControlChairBlockEntity chair) ChairAccess.clearForOwnerChange(chair, owner);
    }
}
