package org.motiquies.retry.mixin;

import net.minecraft.client.gui.screens.Screen;
import org.motiquies.retry.RecoveryScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Limit the existing menu's skin, pointer and theme switch to this additional screen. */
@Pseudo
@Mixin(targets="org.motiquies.menus.MenuTheme",remap=false)
abstract class UsePackMenu {
    @Inject(method="active(Lnet/minecraft/client/gui/screens/Screen;)Z",at=@At("HEAD"),cancellable=true,require=0)
    private static void motiquiesRetry$active(Screen screen,CallbackInfoReturnable<Boolean> cir) {
        if (screen instanceof RecoveryScreen) cir.setReturnValue(true);
    }
}
