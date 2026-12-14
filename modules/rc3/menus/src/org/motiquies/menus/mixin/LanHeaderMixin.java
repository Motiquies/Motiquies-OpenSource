package org.motiquies.menus.mixin;

import net.minecraft.client.gui.screens.multiplayer.ServerSelectionList;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(ServerSelectionList.LANHeader.class)
abstract class LanHeaderMixin {
    @ModifyArg(method = "render", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Lnet/minecraft/network/chat/Component;IIIZ)I"),
        index = 4)
    private int motiquies$scanColor(int previous) {
        return MenuTheme.mutedColor();
    }
}
