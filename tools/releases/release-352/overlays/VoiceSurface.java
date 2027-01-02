package org.motiquies.menus;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.screens.Screen;

/**
 * Marker on the voice screens we style. Screen bounds, input, controls, labels, the input
 * meter, and user state are still owned by Simple Voice Chat. No audio/API dependency.
 */
public interface VoiceSurface {
    /** Coordinates are supplied by the mod after init/resize, including its list offsets. */
    interface Frame {
        void motiquies$drawVoiceFrame(GuiGraphics graphics, int mouseX, int mouseY);
    }

    /** ImageButton paints its own stateful sprite and updates its tooltip after super. */
    interface Icon {}

    static void panel(Screen screen, GuiGraphics graphics, int mouseX, int mouseY,
                      int left, int top, int width, int height, boolean intro) {
        if (Minecraft.getInstance().level == null) {
            MenuTheme.drawDefaultBackground(graphics, screen, mouseX, mouseY);
        }
        var box = VoiceBounds.fit(screen.width, screen.height, left, top, width, height, intro);
        int x = box.x(), y = box.y(), w = box.width(), h = box.height();
        if (w < 3 || h < 3) return;
        var skin = MenuTheme.skin();
        if (x >= 2 && x + w + 2 <= screen.width && y + h + 3 <= screen.height) {
            graphics.fill(x - 2, y + 2, x + w + 2, y + h + 3, 0x1a06161a);
            graphics.fill(x - 1, y + 1, x + w + 1, y + h + 2, 0x1f06161a);
        }
        graphics.fillGradient(x, y, x + w, y + h, WebsiteScene.alpha(skin.header(), .99),
            WebsiteScene.alpha(skin.paper(), .98));
        graphics.renderOutline(x, y, w, h, skin.line());
        WebsiteScene.buttonGradient(graphics, x, y, w, 2, 2, skin);
    }

    static void meter(GuiGraphics graphics, AbstractWidget widget, int x, int y, int width, int height) {
        var skin = MenuTheme.skin();
        boolean focus = widget.active && widget.isHoveredOrFocused();
        int fill = WebsiteScene.mix(skin.paper(), skin.aqua(), focus ? .17 : .09);
        int edge = WebsiteScene.mix(skin.line(), skin.aqua(), focus ? .87 : .39);
        graphics.fill(x, y, x + width, y + height, fill);
        graphics.renderOutline(x, y, width, height, edge);
    }

    static void icon(GuiGraphics graphics, AbstractWidget widget, float alpha) {
        var skin = MenuTheme.skin();
        boolean hover = widget.active && widget.isHoveredOrFocused();
        int x = widget.getX(), y = widget.getY(), width = widget.getWidth(), height = widget.getHeight();
        // The original sprites have black outlines. Keep the small icon well light in both modes.
        int plate = WebsiteScene.mix(WebsiteScene.LIGHT.header(), WebsiteScene.LIGHT.pale(), hover ? .92 : .36);
        graphics.fill(x, y, x + width, y + height, WebsiteScene.alpha(plate, alpha * (widget.active ? 1 : .64)));
        graphics.renderOutline(x, y, width, height, WebsiteScene.alpha(hover ? skin.aqua() : skin.line(), alpha));
    }
}
