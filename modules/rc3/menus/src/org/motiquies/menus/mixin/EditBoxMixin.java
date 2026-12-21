package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(EditBox.class)
abstract class EditBoxMixin {
    @Shadow private int textColor;
    @Shadow private int textColorUneditable;

    @Redirect(method = "renderWidget", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;blitSprite(Lnet/minecraft/resources/ResourceLocation;IIII)V"))
    private void motiquies$editBoxFrame(GuiGraphics graphics, ResourceLocation sprite, int x, int y, int width, int height) {
        if (!MenuTheme.usesWebsiteControls()) {
            graphics.blitSprite(sprite, x, y, width, height);
            return;
        }
        var editBox = (EditBox) (Object) this;
        graphics.fill(x + 1, y + 1, x + width - 1, y + height - 1, MenuTheme.selectionColor());
        graphics.renderOutline(x, y, width, height, editBox.isFocused() ? MenuTheme.controlColor() : MenuTheme.lineColor());
    }

    @Redirect(method = "renderWidget", at = @At(value = "FIELD", target =
        "Lnet/minecraft/client/gui/components/EditBox;textColor:I"))
    private int motiquies$inputText(EditBox editBox) {
        return textColor == EditBox.DEFAULT_TEXT_COLOR && MenuTheme.usesWebsiteControls() ? MenuTheme.textColor() : textColor;
    }

    @Redirect(method = "renderWidget", at = @At(value = "FIELD", target =
        "Lnet/minecraft/client/gui/components/EditBox;textColorUneditable:I"))
    private int motiquies$readOnlyText(EditBox editBox) {
        return textColorUneditable == 0x00707070 && MenuTheme.usesWebsiteControls() ? MenuTheme.mutedColor() : textColorUneditable;
    }

    @ModifyConstant(method = "renderWidget", constant = @Constant(intValue = 0xff808080))
    private int motiquies$inputSuggestion(int original) {
        return MenuTheme.usesWebsiteControls() ? MenuTheme.mutedColor() : original;
    }

    @ModifyConstant(method = "renderWidget", constant = @Constant(intValue = 0xffd0d0d0))
    private int motiquies$inputCaret(int original) {
        return MenuTheme.usesWebsiteControls() ? MenuTheme.textColor() : original;
    }

    @Redirect(method = "renderHighlight", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;fill(Lnet/minecraft/client/renderer/RenderType;IIIII)V"))
    private void motiquies$inputSelection(GuiGraphics graphics, RenderType layer, int x1, int y1, int x2, int y2, int original) {
        if (MenuTheme.usesWebsiteControls()) {
            int highlight = 0x38000000 | (MenuTheme.controlColor() & 0x00ffffff);
            graphics.fill(x1, y1, x2, y2, highlight);
        } else {
            graphics.fill(layer, x1, y1, x2, y2, original);
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
