package org.motiquies.mobilelite.mixin;
import org.motiquies.mobilelite.MobileLite;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/** Only changes the minimum spacing between unsolicited update hints.
 * The first, manual, and periodic sync paths keep their own scheduling. */
@Pseudo
@Mixin(targets="org.motiquies.client.MapUpdateRefresh",remap=false)
abstract class MapRefreshMixin {
    @ModifyConstant(method="take(Ljava/lang/Object;ZZZJ)Z", constant=@Constant(longValue=3000L), remap=false,require=0,allow=1)
    private long motiquies$batchHints(long original) {
        return MobileLite.smoothActive() ? 30000L : original;
    }
}
