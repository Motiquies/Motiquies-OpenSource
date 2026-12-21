package org.motiquies.menus.mixin;

import net.minecraft.client.gui.screens.inventory.tooltip.ClientTextTooltip;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(ClientTextTooltip.class)
abstract class ClientTextTooltipMixin {
    @ModifyArg(method = "renderText", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/Font;drawInBatch(Lnet/minecraft/util/FormattedCharSequence;FFIZLorg/joml/Matrix4f;Lnet/minecraft/client/renderer/MultiBufferSource;Lnet/minecraft/client/gui/Font$DisplayMode;II)I"),
        index = 3)
    private int motiquies$tooltipText(int original) {
        return MenuTheme.usesWebsiteControls() ? MenuTheme.textColor() : original;
    }

    @ModifyArg(method = "renderText", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/Font;drawInBatch(Lnet/minecraft/util/FormattedCharSequence;FFIZLorg/joml/Matrix4f;Lnet/minecraft/client/renderer/MultiBufferSource;Lnet/minecraft/client/gui/Font$DisplayMode;II)I"),
        index = 4)
    private boolean motiquies$tooltipTextShadow(boolean original) {
        return !MenuTheme.usesWebsiteControls() && original;
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
