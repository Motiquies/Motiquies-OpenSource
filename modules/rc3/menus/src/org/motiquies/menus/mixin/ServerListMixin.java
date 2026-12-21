package org.motiquies.menus.mixin;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractSelectionList;
import net.minecraft.client.gui.screens.multiplayer.ServerSelectionList;
import net.minecraft.resources.ResourceLocation;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(AbstractSelectionList.class)
abstract class ServerListMixin {
    @Inject(method = "renderListBackground", at = @At("HEAD"), cancellable = true)
    private void motiquies$paperList(GuiGraphics graphics, CallbackInfo info) {
        if ((Object) this instanceof ServerSelectionList list) {
            graphics.fill(list.getX(), list.getY(), list.getX() + 1, list.getBottom(), MenuTheme.lineColor());
            info.cancel();
        }
    }

    @Inject(method = "renderListSeparators", at = @At("HEAD"), cancellable = true)
    private void motiquies$removeListTextures(GuiGraphics graphics, CallbackInfo info) {
        if ((Object) this instanceof ServerSelectionList) info.cancel();
    }

    @ModifyVariable(method = "renderSelection", at = @At("HEAD"), argsOnly = true, ordinal = 3)
    private int motiquies$selectedOutline(int color) {
        return (Object) this instanceof ServerSelectionList ? MenuTheme.lineColor() : color;
    }

    @ModifyVariable(method = "renderSelection", at = @At("HEAD"), argsOnly = true, ordinal = 4)
    private int motiquies$selectedPaper(int color) {
        return (Object) this instanceof ServerSelectionList ? MenuTheme.selectionColor() : color;
    }

    @Redirect(method = "renderWidget", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/client/gui/GuiGraphics;blitSprite(Lnet/minecraft/resources/ResourceLocation;IIII)V"))
    private void motiquies$scrollbar(GuiGraphics graphics, ResourceLocation sprite, int x, int y, int width, int height) {
        if ((Object) this instanceof ServerSelectionList) {
            int color = sprite.getPath().endsWith("_background") ? MenuTheme.selectionColor() : MenuTheme.lineColor();
            graphics.fill(x + 2, y, x + width - 1, y + height, color);
        } else {
            graphics.blitSprite(sprite, x, y, width, height);
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
