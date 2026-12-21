package org.motiquies.menus;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;

final class BindingScreen extends Screen {
    private final Screen parent;
    private final BindingRequest request;

    BindingScreen(Screen parent, BindingRequest request) {
        super(label("title"));
        this.parent = parent;
        this.request = request;
    }

    @Override
    protected void init() {
        int y = height - 33;
        boolean threeAcross = !ClientPlatform.ANDROID && (width < 475 || height < 224);
        int center = width / 2 - (threeAcross ? 52 : 0);
        int buttonWidth = threeAcross ? 94 : 100;
        addRenderableWidget(Button.builder(label("copy"), button -> {
            minecraft.keyboardHandler.setClipboard(request.command());
            button.setMessage(label("copied"));
        }).bounds(center - buttonWidth - 4, y, buttonWidth, 20).build());
        addRenderableWidget(Button.builder(CommonComponents.GUI_BACK, button -> onClose())
            .bounds(center + 4, y, buttonWidth, 20).build());
        if (!ClientPlatform.ANDROID) {
            addRenderableWidget(threeAcross ? MenuTheme.helpButton(this, center + buttonWidth + 10, y + 1, 97)
                : MenuTheme.helpButton(this, width - MenuPlacement.gutter(width) - 110, y + 1, 110));
        }
    }

    @Override
    public void renderBackground(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        MenuTheme.draw(graphics, this, mouseX, mouseY);
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        int cardWidth = Math.min(width - 32, 390);
        int x = (width - cardWidth) / 2;
        MenuTheme.drawHeroLabel(graphics, this, title, label("subtitle"));
        int commandY = Math.max(MenuPlacement.wordmarkTop(width, height) + (height < 224 ? 53 : 78), height / 2);
        centered(graphics, label("where"), commandY - 14, MenuTheme.controlColor());
        graphics.fill(x, commandY, x + cardWidth, commandY + 27, MenuTheme.selectionColor());
        graphics.fill(x, commandY, x + 2, commandY + 27, MenuTheme.lineColor());
        var pose = graphics.pose();
        pose.pushPose();
        pose.translate(width / 2f, commandY + 8, 0);
        pose.scale(1.35f, 1.35f, 1);
        var command = request.command();
        graphics.drawString(font, command, -font.width(command) / 2, 0, MenuTheme.textColor(), false);
        pose.popPose();
        paragraph(graphics, label(request.code() ? "code" : "name"), commandY + 34, cardWidth - 14);
        if (height >= 224) {
            paragraph(graphics, label("password"), commandY + 58, cardWidth - 14);
        }
    }

    private void centered(GuiGraphics graphics, Component text, int y, int color) {
        graphics.drawString(font, text, (width - font.width(text)) / 2, y, color, false);
    }

    private void paragraph(GuiGraphics graphics, Component text, int y, int maxWidth) {
        for (var line : font.split(text, maxWidth)) {
            graphics.drawString(font, line, (width - font.width(line)) / 2, y, MenuTheme.controlColor(), false);
            y += font.lineHeight + 2;
        }
    }

    @Override
    public void onClose() {
        minecraft.setScreen(parent);
    }

    private static Component label(String key) {
        return Component.translatable("screen.motiquies_menus.binding." + key);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
