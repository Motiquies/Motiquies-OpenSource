package org.motiquies.client;

import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

/** Fits a 320x240 logical viewport (640x480 at GUI scale 2). */
final class MapDownloadScreen extends Screen {
    private final Screen parent;
    private final MapDownloadClient controls;
    private final MapDownloadController controller;
    private final Button[] ranges = new Button[3];
    private Button pause;
    private Button resume;
    private Button refresh;
    private boolean queried;
    private int left;
    private int top;
    private int content;

    MapDownloadScreen(Screen parent, MapDownloadClient controls) {
        super(Component.literal("服务器地图下载"));
        this.parent = parent;
        this.controls = controls;
        this.controller = controls.controller();
    }

    @Override
    protected void init() {
        content = Math.min(360, width - 20);
        left = (width - content) / 2;
        top = Math.max(8, (height - 224) / 2);
        int third = (content - 8) / 3;
        ranges[0] = button("周边3×3区域", left, top + 41, third, () -> controls.request(MapDownloadController.Command.NEARBY));
        ranges[1] = button("当前维度", left + third + 4, top + 41, third, () -> controls.request(MapDownloadController.Command.DIMENSION));
        ranges[2] = button("全服", left + 2 * (third + 4), top + 41, content - 2 * (third + 4), () -> controls.request(MapDownloadController.Command.GLOBAL));
        int half = (content - 4) / 2;
        pause = button("暂停", left, top + 163, half, () -> controls.request(MapDownloadController.Command.PAUSE));
        resume = button("续传", left + half + 4, top + 163, content - half - 4, () -> controls.request(MapDownloadController.Command.RESUME));
        refresh = button("刷新状态", left, top + 187, half, () -> controls.request(MapDownloadController.Command.STATUS));
        button("返回", left + half + 4, top + 187, content - half - 4, this::onClose);
        if (!queried) {
            queried = true;
            controls.request(MapDownloadController.Command.STATUS);
        }
        updateControls();
    }

    private Button button(String label, int x, int y, int w, Runnable action) {
        return addRenderableWidget(Button.builder(Component.literal(label), button -> {
            action.run();
            updateControls();
        }).bounds(x, y, w, 20).build());
    }

    private void updateControls() {
        for (Button range : ranges) range.active = controller.canChoose();
        pause.active = controller.canPause();
        resume.active = controller.canResume();
        refresh.active = controller.canQuery();
    }

    @Override
    public void tick() {
        super.tick();
        updateControls();
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        renderBackground(graphics, mouseX, mouseY, partialTick);
        super.render(graphics, mouseX, mouseY, partialTick);
        graphics.drawCenteredString(font, title, width / 2, top + 1, 0xFFFFFF);
        line(graphics, "选择范围后开始下载，已完成区域会保留。", top + 22, 0xCCCCCC);
        var reply = controller.reply();
        String mode = reply == null ? "NEARBY" : reply.mode();
        line(graphics, "范围：" + rangeName(mode), top + 70, 0xFFFFFF);
        if (reply != null) {
            String queued = reply.queuePosition() > 0 ? " · 排队第" + reply.queuePosition() + "位" : "";
            line(graphics, "状态：" + reply.status() + queued, top + 86, 0xEEEEEE);
            line(graphics, "每人 " + reply.playerKiB() + " KiB/s · 全服 " + reply.totalKiB() + " KiB/s", top + 102, 0xCCCCCC);
            line(graphics, "大型下载名额：" + reply.largeSlots(), top + 118, 0xCCCCCC);
        } else {
            line(graphics, "等待服务器确认后可选择范围。", top + 86, 0xCCCCCC);
        }
        List<FormattedCharSequence> notice = font.split(Component.literal(controller.message()), content);
        for (int i = 0; i < Math.min(2, notice.size()); i++) {
            graphics.drawString(font, notice.get(i), left, top + 136 + i * 10, 0xF3D78B);
        }
        if (notice.size() > 2 && mouseX >= left && mouseX < left + content && mouseY >= top + 136 && mouseY < top + 158) {
            setTooltipForNextRenderPass(Component.literal(controller.message()));
        }
        graphics.drawCenteredString(font, "大范围下载可能需要较长时间。", width / 2, top + 215, 0xAAAAAA);
    }

    private void line(GuiGraphics graphics, String text, int y, int color) {
        graphics.drawString(font, font.plainSubstrByWidth(text, content), left, y, color);
    }

    private static String rangeName(String mode) {
        return switch (mode) {
            case "DIMENSION" -> "当前维度";
            case "GLOBAL" -> "全服";
            case "PAUSED" -> "已暂停";
            default -> "周边3×3区域";
        };
    }

    @Override
    public void onClose() { minecraft.setScreen(parent); }

    @Override
    public boolean isPauseScreen() { return false; }
}
