package org.motiquies.menus.mixin;

import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.multiplayer.SafetyScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(SafetyScreen.class)
abstract class SafetyScreenMixin {
    @Redirect(method = "addFooterButtons", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/components/Button$Builder;build()Lnet/minecraft/client/gui/components/Button;"))
    private Button motiquies$fitWarningButtons(Button.Builder builder) {
        int width = ((SafetyScreen) (Object) this).width;
        return builder.width(Math.max(1, Math.min(150, (width - 48) / 2))).build();
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
