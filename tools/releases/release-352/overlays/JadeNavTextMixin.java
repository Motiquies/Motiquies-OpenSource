package org.motiquies.menus.mixin;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Pseudo
@Mixin(targets = "snownee.jade.gui.config.OptionsNav$Entry", remap = false)
abstract class JadeNavTextMixin {
    @Redirect(method = "render", at = @At(value = "INVOKE", target =
        "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Ljava/lang/String;III)I"),
        require = 0)
    private int motiquies$jadeNavText(GuiGraphics graphics, Font font, String label, int x, int y, int ink,
                                      GuiGraphics page, int index, int top, int left, int width, int height,
                                      int mouseX, int mouseY, boolean hover, float tick) {
        // OptionsNav gives us the row width before clipping its right gutter.
        // Leave room for the list inset, the six-pixel scrollbar and a text gap.
        int available = Math.max(1, left + width - x - 13);
        int raw = font.width(label);
        if (raw <= available) return graphics.drawString(font, label, x, y, ink);
        float scale = available / (float) raw;
        var pose = graphics.pose();
        pose.pushPose();
        try {
            pose.translate(x, y + (1 - scale) * font.lineHeight / 2f, 0);
            pose.scale(scale, scale, 1);
            graphics.drawString(font, label, 0, 0, ink, false);
        } finally {
            pose.popPose();
        }
        return x + available;
    }
}
