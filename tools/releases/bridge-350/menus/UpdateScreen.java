package org.motiquies.menus;

import java.util.Locale;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.neoforged.fml.loading.FMLPaths;

final class UpdateScreen extends Screen {
    private final Screen previous;
    private final boolean mismatch;
    private Button action, copy;
    private BridgeProgress.View last;
    private boolean copied;

    UpdateScreen(Screen previous, String version, boolean mismatch) {
        super(bridgeTitle());
        this.previous = previous;
        this.mismatch = mismatch;
    }

    private static Component label(String zh, String en) {
        return Component.literal(Minecraft.getInstance().getLanguageManager().getSelected().startsWith("zh") ? zh : en);
    }

    static Component badge() { return label("升级进度", "Update progress"); }
    static Component bridgeTitle() {
        return label("正在升级到 " + PackUpdate.TARGET, "Updating to " + PackUpdate.TARGET);
    }

    private static Component status(BridgeProgress.View v) {
        if (v.error()) return switch (v.code()) {
            case "HOLD" -> label("已回退并暂停更新，请保留备份并反馈", "Rolled back. Keep your backup and report this issue.");
            case "CUSTOM" -> label("无法确认原更新器，已保留原文件", "Unrecognized updater. Original files kept.");
            case "SIGNATURE", "DIGEST", "ENGINE_DIGEST", "CONTENT" ->
                label("校验未通过，已停止安装。请换网络重试", "Verification failed. Check your network and retry.");
            case "EXPIRED" -> label("请核对设备日期和时间，若仍失败请反馈", "Check the device clock. Report if this persists.");
            case "LOCAL_CONFLICT" -> label("本地文件有变化，请保留实例并反馈", "Local files differ. Keep your instance and report.");
            case "STORAGE" -> label("存储空间不足。请先腾出空间再重试", "Free some disk space before retrying.");
            case "RECEIPT" -> label("过渡版尚未确认，请保留实例并反馈", "Bridge not confirmed. Keep the instance and report.");
            default -> v.stage().equals("WORKER") ? label("更新器准备失败，请关闭其他实例后重试",
                    "Close other instances and retry updater setup.") :
                    label("请检查网络后重试，已校验的文件会保留", "Check the connection and retry. Verified files are kept.");
        };
        return switch (v.stage()) {
            case "PAUSED" -> label("请在「选项」中打开自动更新", "Turn on automatic updates in Options.");
            case "INDEX" -> label("正在核对更新清单和签名", "Verifying the update index");
            case "ENGINE" -> label("正在校验更新组件", "Verifying the installer");
            case "DOWNLOAD" -> label("正在下载并校验文件  " + v.index() + " / " + v.count(),
                                     "Downloading and checking  " + v.index() + " / " + v.count());
            case "VERIFY" -> label("正在确认下载结果，请稍候", "Checking download integrity");
            case "READY" -> label("更新文件已校验，尚未安装", "Download verified. Installation pending.");
            default -> label("正在检查当前实例", "Checking this instance");
        };
    }

    private Component actionText(BridgeProgress.View v) {
        if (v.ready()) return label("正常退出游戏", "Quit game");
        if (v.retryable()) return label("重试", "Retry");
        return label("复制诊断", "Copy details");
    }

    private void copyReport() {
        minecraft.keyboardHandler.setClipboard(BridgeProgress.view.diagnostic() + " / "
                + (ClientPlatform.ANDROID ? "Android" : "Desktop") + " / .motiquies-update/events.log");
        copied = true;
        last = null;
    }

    @Override protected void init() {
        int w = Math.min(122, (width - 32) / 2);
        int y = Math.min(height - 48, height/2 + 41);
        action = addRenderableWidget(Button.builder(actionText(BridgeProgress.view), b -> {
            var v = BridgeProgress.view;
            if (v.ready()) minecraft.stop();
            else if (v.retryable()) { copied = false; BridgeProgress.start(FMLPaths.GAMEDIR.get()); }
            else copyReport();
        }).bounds(width/2 - w - 3, y, w, 20).build());
        addRenderableWidget(Button.builder(mismatch ? label("返回详情", "Details") : label("返回主菜单", "Main menu"),
                b -> onClose()).bounds(width/2 + 3, y, w, 20).build());
        copy = addRenderableWidget(Button.builder(label("复制诊断", "Copy details"), b -> copyReport())
                .bounds(width/2 - w, y+23, w*2, 20).build());
        last = null;
        refresh(BridgeProgress.view);
    }

    private void refresh(BridgeProgress.View v) {
        if (last == v) return;
        last = v;
        copy.visible = v.ready() || v.retryable();
        action.setMessage(copied && !copy.visible ? label("已复制诊断", "Copied") : actionText(v));
        copy.setMessage(copied ? label("已复制诊断", "Copied") : label("复制诊断", "Copy details"));
    }

    @Override public void renderBackground(GuiGraphics g, int x, int y, float pt) { MenuTheme.draw(g,this,x,y); }

    @Override public void render(GuiGraphics g, int x, int y, float pt) {
        var v = BridgeProgress.view;
        refresh(v);
        super.render(g,x,y,pt);
        int bottom = action.getY() - 5;
        int start = Math.max(22, bottom-118);
        int area = bottom-start;
        int w = Math.min(340, width-22);
        int left = (width-w)/2;
        g.fill(left-3, start-4, left+w+3, bottom, MenuTheme.noteBackground());
        g.renderOutline(left-3, start-4, w+6, area+4, MenuTheme.lineColor());
        Component heading = v.error() ? label("升级未完成", "Update incomplete")
                : v.paused() ? label("自动更新已关", "Updates off")
                : v.ready() ? label("准备好升级到 " + PackUpdate.TARGET, "Ready for " + PackUpdate.TARGET)
                : bridgeTitle();
        center(g, heading, start + 4, w, area < 100 ? 1f : 1.35f, MenuTheme.textColor());
        center(g, label("当前为 " + PackUpdate.LOCAL + " 过渡版   →   " + PackUpdate.TARGET + " 正式版",
                        PackUpdate.LOCAL + " bridge   →   " + PackUpdate.TARGET + " release"),
                        start + area*21/100, w, 1, MenuTheme.controlColor());
        center(g, status(v), start + area*35/100, w, 1, MenuTheme.textColor());
        int barY = start + area*49/100;
        g.fill(left+7, barY, left+w-7, barY+3, MenuTheme.lineColor());
        int extent = (w-14)*v.percent()/100;
        if (extent>0) g.fill(left+7,barY,left+7+extent,barY+3,MenuTheme.controlColor());
        Component count = v.error() ? Component.literal(v.stage()+" / "+v.code())
                : v.paused() ? label("开关关闭期间不会下载", "No downloads while disabled.")
                : v.total()>0 ? Component.literal(String.format(Locale.ROOT,"%d%%     %.2f / %.2f MB",v.percent(),v.done()/1e6,v.total()/1e6))
                : label("第 1 步   准备更新", "Step 1    Checking files");
        center(g,count,start+area*56/100,w,1, MenuTheme.controlColor());
        Component next = v.error() ? Component.literal(".motiquies-update/events.log")
                : v.paused() ? label("开启后再查看升级进度", "Enable updates, then check progress.")
                : v.ready() ? label("还需重启游戏 1 次，退出后再启动同一实例", "1 restart left. Quit and reopen this same instance.")
                : label("请等待下载完成，预计还需重启游戏 1 次", "Wait for the download. Expect 1 game restart.");
        center(g,next,start+area*71/100,w,1, MenuTheme.textColor());
        center(g, v.error() ? label("别删旧实例。新实例可在「选项」导入旧数据", "Keep your old instance. Import in Options in the new one.")
                : label("无需重装。看到 3.5.0 主菜单后再进服", "Wait for the 3.5.0 main menu before joining."),
                start+area*85/100,w,1,MenuTheme.mutedColor());
    }

    private void center(GuiGraphics g, Component text, int y, int w, float size, int color) {
        var pose=g.pose();
        float scale=Math.min(size,(w-8f)/Math.max(1,font.width(text)));
        pose.pushPose();
        pose.translate(width/2f,y,0);
        pose.scale(scale,scale,1);
        g.drawString(font,text,-font.width(text)/2,0,color,false);
        pose.popPose();
    }
    @Override public void onClose() { minecraft.setScreen(previous); }
}
