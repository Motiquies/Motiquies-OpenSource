package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Checkbox;
import net.minecraft.client.gui.components.MultiLineTextWidget;
import net.minecraft.resources.ResourceLocation;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(Checkbox.class)
abstract class CheckboxMixin {
    @Shadow @Final private MultiLineTextWidget textWidget;

    @Redirect(method = "renderWidget", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;blitSprite(Lnet/minecraft/resources/ResourceLocation;IIII)V"))
    private void motiquies$themedCheckbox(GuiGraphics graphics, ResourceLocation sprite, int x, int y, int width, int height) {
        if (!MenuTheme.usesWebsiteControls()) {
            graphics.blitSprite(sprite, x, y, width, height);
            return;
        }
        var box = (Checkbox) (Object) this;
        int ink = box.active ? MenuTheme.controlColor() : MenuTheme.mutedColor();
        textWidget.setColor(ink);
        graphics.fill(x, y, x + width, y + height, MenuTheme.selectionColor());
        graphics.renderOutline(x, y, width, height,
            box.isHoveredOrFocused() ? ink : MenuTheme.lineColor());
        if (box.selected()) {
            int middle = y + height / 2;
            for (int step = 0; step < 4; step++) {
                graphics.fill(x + 3 + step, middle + step - 1, x + 5 + step, middle + step + 1, ink);
            }
            for (int step = 0; step < 7; step++) {
                graphics.fill(x + 6 + step, middle + 2 - step, x + 8 + step, middle + 4 - step, ink);
            }
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
