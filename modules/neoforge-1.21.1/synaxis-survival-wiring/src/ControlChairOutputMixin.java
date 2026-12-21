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
