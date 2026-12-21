package org.motiquies.client.pattern.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.MultiPlayerGameMode;
import net.minecraft.world.level.GameType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(targets = "com.cak.pattern_schematics.foundation.mirror.PatternSchematicHandler", remap = false)
class PatternSchematicTickMixin {
    @Redirect(method = "tick()V", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/multiplayer/MultiPlayerGameMode;getPlayerMode()Lnet/minecraft/world/level/GameType;"), require = 1)
    private GameType motiquies$modeWhileDisconnecting(MultiPlayerGameMode gameMode) {
        // Use the handler's existing spectator branch to clear the in-flight client preview.
        return gameMode == null || Minecraft.getInstance().player == null
                ? GameType.SPECTATOR : gameMode.getPlayerMode();
    }
}
