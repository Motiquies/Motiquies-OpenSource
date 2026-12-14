package org.motiquies.androidcompat.mixin;

import com.seibel.distanthorizons.core.level.DhClientLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Pseudo
@Mixin(targets = "com.seibel.distanthorizons.core.world.DhClientWorld", remap = false)
public class DhClientUnloadMixin {
    @Redirect(method = "unloadLevel(Lcom/seibel/distanthorizons/core/wrapperInterfaces/world/ILevelWrapper;)Z",
            at = @At(value = "INVOKE", target = "Lcom/seibel/distanthorizons/core/level/DhClientLevel;close()V"),
            remap = false, require = 1)
    private void motiquies$closeRemovedLevel(DhClientLevel removed) {
        // The other unload caller may already have removed and closed this entry.
        if (removed != null) {
            removed.close();
        }
    }
}
