package org.motiquies.synaxiswiring.mixin;

import com.verr1.synaxis.foundation.network.ControllerWireAddConnectionPayload;
import com.verr1.synaxis.foundation.network.ControllerWireRemoveConnectionPayload;
import com.verr1.synaxis.foundation.network.SynaxisPackets;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;
import org.motiquies.synaxiswiring.SurvivalWiring;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = SynaxisPackets.class, remap = false)
abstract class ControllerWirePermissionsMixin {
    @Inject(method = "handleControllerWireAddConnection", at = @At("HEAD"), cancellable = true)
    private static void motiquies$checkAdd(ControllerWireAddConnectionPayload payload, IPayloadContext context, CallbackInfo callback) {
        motiquies$check(context, payload.source(), payload.sink(), callback);
    }

    @Inject(method = "handleControllerWireRemoveConnection", at = @At("HEAD"), cancellable = true)
    private static void motiquies$checkRemove(ControllerWireRemoveConnectionPayload payload, IPayloadContext context, CallbackInfo callback) {
        motiquies$check(context, payload.source(), payload.sink(), callback);
    }

    @Unique
    private static void motiquies$check(IPayloadContext context, BlockPos start, BlockPos end, CallbackInfo callback) {
        if (context.player() instanceof ServerPlayer player && !SurvivalWiring.allows(player, start, end)) {
            callback.cancel();
            player.displayClientMessage(Component.literal("控制线缆：请在接收器附近，连接自己放置的控制设备和接收器。"), true);
        }
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-survival-wiring
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-survival-wiring/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
