package org.motiquies.retry;

import org.motiquies.menus.MenuTheme;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.ConfirmLinkScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import static org.motiquies.retry.RetryClient.tr;
import static org.motiquies.retry.Evidence.*;

public final class RecoveryScreen extends Screen {
    enum Page { STATUS, HELP, MANUAL, CONFIRM, WORKING, DONE, BLOCKED }
    private int ink, accent, muted, warning;
    private final java.util.List<Button> selected=new java.util.ArrayList<>();
    static final String URL="https://motiquies.yuchan.moe/server-download.html";
    private final RetryClient client;
    private final Screen parent;
    private final RetryGate.Status incident;
    private Page page;
    private Panel p;
    private boolean copied,copyFailed;

    RecoveryScreen(RetryClient client, Screen parent, Page page) {
        super(Component.literal(tr("自动更新未完成","Update incomplete")));
        this.client=client;
        this.parent=parent;
        this.incident=client.issue();
        this.page=page;
    }
    private void show(Page next) {
        page=next; copied=false; copyFailed=false;
        rebuildWidgets();
    }
    void finished() { show(client.armed()?Page.DONE:Page.BLOCKED); }
    @Override public boolean shouldCloseOnEsc() { return !client.busy(); }
    @Override public void onClose() { if (!client.busy()) minecraft.setScreen(parent); }

    private void control(int x,int y,int width,String label,int style,Button.OnPress press) {
        Button control=addRenderableWidget(Button.builder(Component.literal(label),press).bounds(x,y,width,p.control()).build());
        if (style!=0) selected.add(control);
    }
    private void pair(String action,Button.OnPress press,String back,Button.OnPress cancel) {
        int w=(p.inner()-6)/2;
        control(p.left(),p.foot(),w,action,1,press);
        control(p.left()+w+6,p.foot(),p.inner()-w-6,back,0,cancel);
    }
    private String copyText() {
        return copyFailed?tr("复制失败","Copy failed"):copied?tr("已复制","Copied"):tr("复制诊断信息","Copy report");
    }
    private void copy(Button b) {
        try {
            minecraft.keyboardHandler.setClipboard(client.report());
            copied=true;
        } catch (RuntimeException e) { copyFailed=true; }
        b.setMessage(Component.literal(copyText()));
    }
    @Override protected void init() {
        p=Panel.fit(width,height);
        selected.clear();
        if (client.armed() && !client.busy()) page=Page.DONE;
        if (page==Page.WORKING) return;
        if (page==Page.CONFIRM) {
            pair(tr("确认，下次启动重试","Confirm retry"),b->{
                if (!client.canRetry()) { show(Page.BLOCKED); return; }
                show(Page.WORKING);
                client.request(this);
            },tr("取消","Cancel"),b->show(Page.STATUS));
            return;
        }
        if (page==Page.DONE) {
            pair(tr("正常退出游戏","Quit game"),b->{client.exiting();minecraft.stop();},
                tr("稍后退出","Quit later"),b->onClose());
            return;
        }
        int tab=(p.inner()-8)/3;
        control(p.left(),p.nav(),tab,tr("失败详情","Details"),page==Page.STATUS || page==Page.BLOCKED?2:0,
                b->show(Page.STATUS));
        control(p.left()+tab+4,p.nav(),tab,tr("反馈指南","How to report"),page==Page.HELP?2:0,b->show(Page.HELP));
        control(p.left()+tab*2+8,p.nav(),p.inner()-tab*2-8,tr("手动更新","Manual update"),page==Page.MANUAL?2:0,
                b->show(Page.MANUAL));
        int third=Math.max(62,p.inner()/4), right=p.right()-third;
        int middle=Math.max(83,p.inner()/3), x=right-middle-4;
        if (client.canRetry()) {
            control(p.left(),p.foot(),x-p.left()-4,RetryClient.retryLabel(),1,b->show(Page.CONFIRM));
        } else {
            control(p.left(),p.foot(),x-p.left()-4,tr("查看反馈指南","How to report"),1,b->show(Page.HELP));
        }
        if (page==Page.MANUAL) {
            control(x,p.foot(),middle,tr("前往官网下载","Downloads"),0,ConfirmLinkScreen.confirmLink(this,URL));
        } else control(x,p.foot(),middle,copyText(),0,this::copy);
        control(right,p.foot(),third,tr("稍后处理","Later"),0,b->onClose());
    }
    private void text(GuiGraphics g,String value,int x,int center,int maxWidth,float size,int color) {
        float s=Math.min(size,maxWidth/(float)Math.max(1,font.width(value)));
        var pose=g.pose();
        pose.pushPose();
        pose.translate(x,center-(font.lineHeight-1)*s/2,0);
        pose.scale(s,s,1);
        g.drawString(font,value,0,0,color,false);
        pose.popPose();
    }
    private void line(GuiGraphics g,int n,String value,int color) {
        text(g,value,p.left()+8,p.text(n),p.inner()-16,n==0 && p.area()>=100?1.12f:1,color);
    }
    private void line(GuiGraphics g,int n,String value) { line(g,n,value,n==0?ink:muted); }
    private String reason() {
        var f=incident.fault();
        if (f.rollback()) {
            String when=client.previous();
            if (when.contains("NO_COMMIT"))
                return tr("启动时未找到安装完成标记。","The install marker was missing at startup.");
            if (when.contains("CORE_DIFF"))
                return tr("上次启动的核心模组与目标版本不一致。","The core mod versions did not match.");
            if (when.contains("TITLE_LEFT"))
                return tr("主菜单确认完成前，画面已切换。","The title changed before startup confirmation.");
            if (when.contains("NO_RECEIPT") || when.contains("ACK_OTHER"))
                return tr("已到主菜单，但完成记录缺失或不匹配。","The title loaded without a valid confirmation.");
            if (when.contains("OVERLAP"))
                return tr("检测到同时启动。请先退出其他游戏窗口。","Concurrent launch detected. Close other instances.");
            return tr("上次启动没有留下有效的完成记录。","A valid startup confirmation was missing.");
        }
        if (f.stage().equals("RECOVERY")) return tr("上次恢复尚未完成，请联系维护组。","Recovery failed. Contact the team.");
        return switch (f.code()) {
            case "CONTENT","DIGEST","ENGINE_DIGEST","SIGNATURE" ->
                tr("文件或签名校验未通过，请保留现场。","Verification failed. Keep your files.");
            case "LOCAL_CONFLICT","CUSTOM" ->
                tr("检测到本地文件变动，请先反馈。","Local files differ. Report before retrying.");
            case "EXPIRED" -> tr("请先核对设备日期、时间与时区。","Check the clock and time zone.");
            case "STORAGE" -> tr("可用空间不足，请先腾出空间。","Free some space before retrying.");
            case "TIMEOUT","TLS","CONNECT","DNS","ROUTES" ->
                tr("未能完成网络请求，请先检查网络。","Check the connection before retrying.");
            case "ACCESS" -> tr("无法写入，请检查文件占用和访问权限。","Check for open files and access permissions.");
            default -> switch (f.stage()) {
                case "INDEX" -> tr("更新清单获取或验证失败。","Index download or validation failed.");
                case "ENGINE","DOWNLOAD" -> tr("下载或校验未完成，建议先反馈。","Transfer or validation failed. Report first.");
                case "WORKER" -> tr("更新器交接失败，请先关闭其他实例。","Updater handoff failed. Close other instances.");
                default -> tr("暂时无法确定原因，反馈时请附诊断信息。","Cause unknown. Include the report.");
            };
        };
    }
    private String blocked() {
        return switch (client.reason()) {
            case "OVERLAP","BUSY" -> tr("另一个启动进程可能仍在运行。","Another launch may still be active.");
            case "UPDATER" -> tr("未找到可用的原更新器。","Original updater not found.");
            case "DISABLED" -> tr("你已关闭自动更新。","Automatic updates are off.");
            case "CHANGED","LINK","BACKUP","JOURNAL" -> tr("更新记录或原文件有变化。","The recorded files have changed.");
            case "ACCESS","IO" -> tr("无法读写更新记录。","Unable to access update state.");
            default -> tr("无法安全确认当前状态。","State could not be verified.");
        };
    }
    private String destination() {
        var f=incident.fault();
        String to=f.target();
        if (to.equals(UNKNOWN)) return tr("当前版本  ","Current  ")+incident.current();
        if (to.equals(BRIDGE))
            return tr("当前 "+incident.current()+"   未完成 "+BRIDGE+" 过渡版   目标 "+RELEASE,
                    "Current "+incident.current()+"   Failed "+BRIDGE+" bridge   Goal "+RELEASE);
        return tr("当前  ","Current  ")+incident.current()+tr("     未完成  ","     Failed  ")+to;
    }
    private void content(GuiGraphics g) {
        switch (page) {
            case STATUS -> {
                line(g,0,destination());
                line(g,1,reason());
                line(g,2,tr("错误标识  ","Reference  ")+incident.fault().tag(),accent);
                line(g,3,tr("请先保留当前实例和存档，不要反复重装。","Keep your instance and saves. Do not reinstall."),warning);
                line(g,4,tr("点「复制诊断信息」，按「反馈指南」联系维护组。","Copy the report. See How to report."));
                line(g,5,client.canRetry()?tr("不点重试，重新启动也不会继续升级。","Updates stay paused until you choose retry.")
                        :tr("为保护原文件，先按反馈指南处理。","Keep your files and follow How to report."));
            }
            case HELP -> {
                line(g,0,tr("先复制诊断信息，再向维护组反馈","Copy the report, then contact support"));
                line(g,1,tr("1  写上设备、启动器和最后看到的画面。","1  Add device, launcher and last screen."));
                line(g,2,tr("2  在 QQ 群或 Discord 联系维护组，粘贴摘要。","2  Send the summary to staff via QQ or Discord."));
                line(g,3,tr("3  如需日志，在游戏目录显示隐藏文件。","3  If asked for logs, show hidden files in the instance."));
                line(g,4,".motiquies-update   /   support.log   +   events.log",accent);
                line(g,5,tr("发前检查隐私。不要发密码、验证码或整个实例。","Check privacy. Never send passwords, codes or game files."),warning);
            }
            case MANUAL -> {
                line(g,0,tr("想先继续玩，可以把个人资料导入新实例","Import your data into a new instance"));
                line(g,1,tr("保留旧实例和备份，不要覆盖原目录。","Keep the old folder and backup intact."),warning);
                line(g,2,tr("1  从官网下载完整包，导入为另一个实例。","1  Import the official pack as a separate instance."));
                line(g,3,tr("2  启动新实例，打开「选项 → Motiquies 数据迁移」。","2  Open Options → Motiquies Data Migration."));
                line(g,4,tr("3  选择旧游戏目录，预览后再导入。","3  Select the old game folder. Preview before importing."));
                line(g,5,client.canRetry()?tr("想在原实例更新，可用下方的重试按钮。","To update in place, use Retry below.")
                    :tr("请先按「反馈指南」联系维护组。","See How to report for help."),accent);
            }
            case CONFIRM -> {
                line(g,0,destination());
                line(g,1,tr("重新尝试前会核对更新状态和还原记录。","The updater records will be checked first."));
                line(g,2,tr("不会重装游戏，也不会清空个人设置。","Your settings and instance will be kept."));
                line(g,3,tr("确认后，请正常退出并再开同一个实例。","Confirm, quit normally and launch the same instance."),accent);
                line(g,4,tr("若出现过渡版，请等待它提示可以重启。","Wait for any bridge download to finish."));
                line(g,5,tr("若升级再次失败，自动更新会再次暂停。","If it fails again, updates will pause again."));
            }
            case WORKING -> {
                line(g,1,tr("正在核对上次更新记录","Checking update records"));
                line(g,3,tr("请保持游戏开启。","Keep the game open."),accent);
            }
            case DONE -> {
                line(g,0,tr("已安排重试，升级还没有完成","Retry scheduled. Update still pending."));
                line(g,1,tr("1  点「正常退出游戏」，等游戏窗口完全关闭。","1  Quit normally and wait for the game to close."));
                line(g,2,tr("2  在启动器里重新打开刚才的实例。","2  Reopen this same instance in your launcher."));
                line(g,3,tr("3  等主菜单加载完成，请勿中途强退。","3  Let the main menu finish loading."),accent);
                line(g,4,tr("过渡版还需按屏幕提示再次重启。","A bridge may ask you to restart once more."));
                line(g,5,tr("以游戏内版本为准，实例名称可能仍是旧的。","Check the in-game version, not the folder name."));
            }
            case BLOCKED -> {
                line(g,0,blocked(),warning);
                line(g,1,tr("保护仍保留。不要删除或修改更新目录。","Protection is still in place. Keep the update folder."));
                line(g,2,tr("错误标识  ","Reference  ")+client.reason(),accent);
                line(g,3,tr("请完全关闭其他实例，保留存档和备份。","Close other instances and keep backups."));
                line(g,4,tr("复制诊断信息，按「反馈指南」联系维护组。","Copy the report and contact support."));
                line(g,5,tr("也可以从「手动更新」了解如何导入个人资料。","See Manual update to import your data."));
            }
        }
    }
    @Override public void renderBackground(GuiGraphics g,int mx,int my,float dt) {
        MenuTheme.draw(g,this,mx,my);
        ink=MenuTheme.textColor();
        muted=MenuTheme.mutedColor();
        accent=MenuTheme.controlColor();
        boolean dark=((ink>>>8)&255)>128;
        warning=dark?0xFFFFCD92:0xFF924419;
        paint(g,heading(),dark);
    }
    private String heading() {
        return switch(page) {
            case DONE -> tr("下次启动将重试","Retry scheduled");
            case WORKING -> tr("正在检查","Checking files");
            case CONFIRM -> tr("确认重试自动更新","Confirm retry");
            case BLOCKED -> tr("暂时无法重试","Unable to retry");
            default -> incident.fault().rollback()?tr("升级失败，已回退","Update rolled back"):tr("自动更新未完成","Update incomplete");
        };
    }
    private void paint(GuiGraphics g,String heading,boolean dark) {
        int headerY=p.y()+(p.nav()-p.y())/2-1;
        float scale=Math.min(p.height()<190?1.1f:1.36f,(p.inner()-20f)/Math.max(1,font.width(heading)));
        text(g,heading,Math.round((width-font.width(heading)*scale)/2),headerY,p.inner(),scale,ink);
        for (Button b:selected) {
            int x=b.getX(),y=b.getY(),w=b.getWidth(),h=b.getHeight();
            g.fill(x+1,y+1,x+w-1,y+h-1,(MenuTheme.selectionColor()&0xFFFFFF)|0xB0000000);
            g.fill(x,y+h+1,x+w,y+h+2,accent);
        }
        int left=p.left(),right=p.right(),top=p.top(),bottom=top+p.area();
        g.fill(left,top,right,bottom,dark?0xE60E1013:0xE6FDFDFD);
        g.renderOutline(left,top,p.inner(),p.area(),MenuTheme.lineColor());
        g.fill(left+8,top+p.area()/2,right-8,top+p.area()/2+1,MenuTheme.lineColor());
        content(g);
    }
    @Override public Component getNarrationMessage() {
        String message=switch (page) {
            case HELP -> tr("先复制诊断信息，再联系维护组。","Copy the report and contact support.");
            case MANUAL -> tr("使用新实例的数据迁移。","Use data migration in a new instance.");
            case WORKING -> tr("请保持游戏开启。","Keep the game open.");
            case DONE -> tr("请正常退出，再启动同一实例。","Quit normally, then open this same instance.");
            case BLOCKED -> blocked();
            default -> destination()+". "+reason();
        };
        return Component.literal(heading()+". "+message);
    }
}
