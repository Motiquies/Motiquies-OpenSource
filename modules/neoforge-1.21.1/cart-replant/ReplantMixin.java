package moe.motiquies.replant.mixin;

import com.simibubi.create.content.kinetics.deployer.DeployerFakePlayer;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.neoforge.event.level.BlockEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Skip only the login listener on a fresh, single sapling planted by a cart.
 * Never change event cancellation, player sessions, claims or other listeners. */
@Mixin(targets="org.xiyu.yee.xiyuslogin.event.PlayerEventHandler",remap=false)
abstract class ReplantMixin {
    @Inject(method="onBlockPlace(Lnet/neoforged/neoforge/event/level/BlockEvent$EntityPlaceEvent;)V",
            at=@At("HEAD"),cancellable=true,remap=false,require=1,allow=1)
    private static void motiquies$replant(BlockEvent.EntityPlaceEvent event, CallbackInfo callback) {
        if (event.getClass()!=BlockEvent.EntityPlaceEvent.class || event.isCanceled()) return;
        if (!(event.getEntity() instanceof DeployerFakePlayer hand)
                || hand.getClass()!=DeployerFakePlayer.class || !hand.onMinecartContraption
                || hand.getUUID().equals(DeployerFakePlayer.fallbackID)) return;
        var state=event.getPlacedBlock();
        if (!state.is(Blocks.CHERRY_SAPLING) && !state.is(Blocks.OAK_SAPLING)
                && !state.is(Blocks.SPRUCE_SAPLING) && !state.is(Blocks.BIRCH_SAPLING)) return;
        if (!event.getBlockSnapshot().getState().isAir()
                || !event.getLevel().getBlockState(event.getPos().below()).is(Blocks.DIRT)) return;
        callback.cancel();
    }
}
