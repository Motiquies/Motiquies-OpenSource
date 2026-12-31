package org.motiquies.menus;

import net.minecraft.client.gui.GuiGraphics;
import java.nio.file.*;
import net.neoforged.fml.loading.FMLPaths;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.ConfirmLinkScreen;
import net.minecraft.network.chat.Component;

final class UpdateScreen extends Screen {
    static String issue(){
        Path dir=FMLPaths.GAMEDIR.get().resolve(".motiquies-update");
        Path f=dir.resolve("failure.txt");
        try{
            if(Files.isSymbolicLink(dir))return "";
            if(Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)&&Files.size(f)<512){
                String r=Files.readString(f).strip();
                if(r.matches("[0-9TZ.:\\-]+ [A-Z]+ [A-Z0-9_]+ [0-9.RC?\\-]+ [0-9.RC?\\-]+ [A-Za-z0-9_$]+"))return r;
            }
            if(Files.exists(dir.resolve("hold")))return "0 ROLLBACK HOLD ? ? Rollback";
        }catch(Exception ignored){}
        return "";
    }
    private static Component label(String zh,String en){
        return Component.literal(Minecraft.getInstance().getLanguageManager().getSelected().startsWith("zh")?zh:en);
    }
    static Component warning(){return label("更新异常","Update issue");}
    private final String report=issue();
    private Component message(){
        String[] parts=report.split(" ");
        if(parts[2].equals("SIGNATURE"))return label("更新清单签名无效，已拒绝安装","Invalid signature. Update rejected.");
        if(parts[2].equals("EXPIRED"))return label("清单已过期或系统时间有误，请检查日期","Check your clock or report an expired index.");
        return switch(parts[1]){
            case "ROLLBACK" -> label("更新已回退，自动更新暂停，请反馈","Rolled back. Updates paused. Please report.");
            case "LOCAL","VERIFY" -> label("本地文件校验未通过，请保留原文件","Local check failed. Keep your files.");
            case "DOWNLOAD","INDEX","ENGINE" -> label("获取或校验更新失败，请检查网络后重启","Check failed. Check network and restart.");
            case "RECOVERY" -> label("恢复失败，请勿删除备份","Recovery failed. Keep your backups.");
            case "WORKER" -> label("更新器替换失败，请完全退出后重试","Updater replacement failed. Quit and retry.");
            default -> label("自动更新失败，请保留现场并反馈","Update failed. Keep files and report.");
        };
    }
    private final Screen previous;
    private final String version;
    private final boolean mismatch;
    UpdateScreen(Screen previous,String version,boolean mismatch){
        super(text(mismatch?"mismatch":"title"));
        this.previous=previous;
        this.version=version;
        this.mismatch=mismatch;
    }
    static Component text(String key,Object... args){return Component.translatable("screen.motiquies_menus.update."+key,args);}
    protected void init(){
        if(!report.isEmpty()){
            int w=Math.min(128,(width-26)/2),y=Math.min(height-25,height/2+48);
            addRenderableWidget(Button.builder(label("复制诊断","Copy details"),b->{
                minecraft.keyboardHandler.setClipboard("Motiquies "+PackUpdate.LOCAL+" / "+(ClientPlatform.ANDROID?"Android":"Desktop")+" / "+report);
                b.setMessage(label("已复制","Copied"));
            }).bounds(width/2-w-3,y,w,20).build());
            addRenderableWidget(Button.builder(text("back"),b->onClose()).bounds(width/2+3,y,w,20).build());
            if(height>=188&&!ClientPlatform.ANDROID)addRenderableWidget(Button.builder(text("download"),ConfirmLinkScreen.confirmLink(this,PackUpdate.PAGE)).bounds(width/2-w,y+24,w*2,20).build());
            return;
        }
        int y=height/2+39, w=Math.min(130,(width-32)/2);
        if(!ClientPlatform.ANDROID) addRenderableWidget(Button.builder(text("download"),ConfirmLinkScreen.confirmLink(this,PackUpdate.PAGE))
            .bounds(width/2-w-3,y,w,20).build());
        addRenderableWidget(Button.builder(text(mismatch?"details":"back"),b->onClose())
            .bounds(ClientPlatform.ANDROID?(width-w)/2:width/2+3,y,w,20).build());
    }
    public void renderBackground(GuiGraphics g,int x,int y,float pt){MenuTheme.draw(g,this,x,y);}
    public void render(GuiGraphics g,int x,int y,float pt){
        super.render(g,x,y,pt);
        int mid=height/2;
        if(!report.isEmpty()){
            String[] fields=report.split(" ");
            center(g,warning(),mid-57);
            String target=fields[4].equals("?")?version:fields[4];
            String source=fields[3].equals("?")?PackUpdate.LOCAL:fields[3];
            center(g,Component.literal("Motiquies "+source+(target.isEmpty()||target.equals(source)?"":" → "+target)),mid-40);
            center(g,message(),mid-24);
            center(g,Component.literal(fields[1]+" / "+fields[2]),mid-9);
            center(g,label("请反馈复制的诊断信息及游戏目录内的日志","Share copied details and this game log"),mid+10);
            center(g,Component.literal(".motiquies-update/events.log"),mid+25);
            return;
        }
        var pose=g.pose();
        pose.pushPose();pose.translate(width/2f,mid-46,0);
        float s=Math.min(1.65f,(width-30f)/Math.max(1,font.width(title)));
        pose.scale(s,s,1);g.drawString(font,title,-font.width(title)/2,0,MenuTheme.textColor(),false);pose.popPose();
        center(g,Component.literal(PackUpdate.LOCAL+"   →   "+version),mid-18);
        center(g,text("tip"),mid-2);
        if(ClientPlatform.ANDROID){
            int yy=mid+13;
            for(var line:font.split(Component.literal(PackUpdate.PAGE),width-24)){
                g.drawString(font,line,(width-font.width(line))/2,yy,MenuTheme.textColor(),false);yy+=10;
            }
        }
    }
    private void center(GuiGraphics g,Component c,int y){
        var p=g.pose();p.pushPose();p.translate(width/2f,y,0);
        float zoom=Math.min(1f,(width-16f)/Math.max(1,font.width(c)));
        p.scale(zoom,zoom,1);g.drawString(font,c,-font.width(c)/2,0,MenuTheme.controlColor(),false);p.popPose();
    }
    public void onClose(){minecraft.setScreen(previous);}
}
