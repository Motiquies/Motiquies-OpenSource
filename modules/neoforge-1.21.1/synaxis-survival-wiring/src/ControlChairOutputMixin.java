package org.motiquies.synaxiswiring.mixin;

import com.verr1.synaxis.content.blocks.controlchair.ControlChairBlockEntity;
import com.verr1.synaxis.foundation.controllerwire.ControllerWireNetworkManager;
import net.minecraft.server.level.ServerLevel;
import org.motiquies.synaxiswiring.ChairAccess;
import org.motiquies.synaxiswiring.SurvivalWiring;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = ControlChairBlockEntity.class, remap = false)
abstract class ControlChairOutputMixin {
    @Inject(method = "publishControllerWireSignals", at = @At("HEAD"), cancellable = true)
    private void motiquies$requireChairOwner(CallbackInfo callback) {
        var chair = (ControlChairBlockEntity) (Object) this;
        if (chair.getLevel() instanceof ServerLevel level && SurvivalWiring.hasChairOwner(chair)) {
            var pilot = chair.currentPilotId();
            if (pilot != null && (!ChairAccess.has(chair, pilot, ChairAccess.DRIVE) || level.getServer().getPlayerList().getPlayer(pilot) == null)) {
                ControllerWireNetworkManager.clearSignals(level, chair.getBlockPos());
                callback.cancel();
            }
        }
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-survival-wiring
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-survival-wiring/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
