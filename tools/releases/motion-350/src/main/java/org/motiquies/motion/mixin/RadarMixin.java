package org.motiquies.motion.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import org.motiquies.motion.Options;
import org.motiquies.motion.RadarPass;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(targets = "xaero.hud.minimap.radar.state.RadarStateUpdater", remap = false)
abstract class RadarMixin {
    @WrapMethod(method = "update", require = 0)
    private void motiquies$scan(ClientLevel level, Entity camera, Player player, Operation<Void> update) {
        if (!Options.radar || player == null) {
            update.call(level, camera, player);
            return;
        }
        RadarPass pass = RadarPass.enter(player);
        try {
            update.call(level, camera, player);
        } finally {
            pass.exit();
        }
    }
}
