package org.motiquies.synaxiswiring.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.PistonType;
import org.motiquies.synaxiswiring.SurvivalWiring;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(LevelChunk.class)
abstract class ReceiverReplacementMixin {
    @Inject(method = "setBlockState", at = @At("RETURN"))
    private void motiquies$forgetReceiver(BlockPos pos, BlockState state, boolean moving, CallbackInfoReturnable<BlockState> callback) {
        BlockState previous = callback.getReturnValue();
        if (previous == null || previous.getBlock() == state.getBlock()) return;
        if (previous.is(Blocks.MOVING_PISTON)) {
            var type = previous.getValue(BlockStateProperties.PISTON_TYPE);
            if (state.is(type == PistonType.STICKY ? Blocks.STICKY_PISTON : Blocks.PISTON)) return;
        } else if (!SurvivalWiring.receiver(previous)) {
            return;
        } else if (state.is(Blocks.MOVING_PISTON) && previous.hasProperty(BlockStateProperties.EXTENDED)
                && previous.getValue(BlockStateProperties.EXTENDED)) {
            // A retracting piston temporarily swaps its own base for a moving block.
            return;
        }
        if (((LevelChunk) (Object) this).getLevel() instanceof ServerLevel level && level.getServer().isSameThread()) {
            SurvivalWiring.forgetReceiver(level, pos);
        }
    }
}
