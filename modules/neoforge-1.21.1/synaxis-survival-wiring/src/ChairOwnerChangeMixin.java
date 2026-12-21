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

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-survival-wiring
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-survival-wiring/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
