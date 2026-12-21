package org.motiquies.menus.mixin;

import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.multiplayer.SafetyScreen;
import net.minecraft.client.gui.screens.multiplayer.WarningScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(WarningScreen.class)
abstract class WarningScreenMixin {
    @ModifyArg(method = "init", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/components/FocusableTextWidget;<init>(ILnet/minecraft/network/chat/Component;Lnet/minecraft/client/gui/Font;I)V"), index = 0)
    private int motiquies$initialWidth(int original) {
        return warningWidth(original);
    }

    @ModifyArg(method = "repositionElements", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/components/FocusableTextWidget;setMaxWidth(I)Lnet/minecraft/client/gui/components/MultiLineTextWidget;"), index = 0)
    private int motiquies$resizedWidth(int original) {
        return warningWidth(original);
    }

    private int warningWidth(int original) {
        Screen screen = (Screen) (Object) this;
        return screen instanceof SafetyScreen ? Math.clamp(screen.width - 88, 1, 432) : original;
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
