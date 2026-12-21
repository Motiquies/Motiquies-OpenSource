package org.motiquies.mobilelite;

import java.io.IOException;
import net.neoforged.fml.loading.FMLPaths;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.options.OptionsSubScreen;
import net.minecraft.network.chat.Component;
import org.motiquies.menus.MenuTheme;
import static org.motiquies.mobilelite.LiteProfile.*;
import static org.motiquies.mobilelite.MobileLite.*;

final class LiteScreen extends OptionsSubScreen {
    private final Screen previous;
    private State state;
    private Values now,target;
    private boolean smooth;
    private Component error;
    private int left,w,y;
    LiteScreen(Screen previous) {
        super(previous,Minecraft.getInstance().options,label("轻量模式","Lite mode"));
        this.previous=previous;
    }
    @Override protected void addOptions(){}
    @Override protected void repositionElements(){refresh();}
    @Override public void onClose(){minecraft.setScreen(previous);}
    private void refresh(){if(minecraft!=null)rebuildWidgets();}
    static Values current(){
        var o=Minecraft.getInstance().options;
        return new Values(o.renderDistance().get(),o.framerateLimit().get(),o.biomeBlendRadius().get(),o.particles().get().ordinal());
    }
    static void change(Values from,Values to){
        var o=Minecraft.getInstance().options;
        if(from.view()!=to.view())o.renderDistance().set(to.view());
        if(from.rate()!=to.rate())o.framerateLimit().set(to.rate());
        if(from.blend()!=to.blend())o.biomeBlendRadius().set(to.blend());
        if(from.particles()!=to.particles())o.particles().set(ParticleStatus.values()[to.particles()]);
        if(!from.equals(to))o.save();
    }
    static void savePreset(Values now,Values target,State state,boolean smooth,boolean automatic)throws IOException{
            var minecraft=Minecraft.getInstance();

            if(!current().equals(now)||!read(record()).equals(state))throw new IOException("Stale");
            boolean restore=state.original()!=null;
            if(minecraft.level!=null||minecraft.getConnection()!=null)throw new IOException("Disconnect first");
            Extras before=smooth?Smooth.read():null;
            Extras extraTarget=smooth?(restore?state.extra().restore(before,Smooth.preset()):Smooth.preset()):null;
            if(!restore)write(record(),state,new State(true,now,before,automatic));
            change(now,target);
            if(smooth)Smooth.change(before,extraTarget);
            if(!current().equals(target))throw new IOException("Options did not apply");
            if(!now.equals(target))verifySaved(FMLPaths.GAMEDIR.get().resolve("options.txt"),target);
            if(restore)write(record(),state,automatic?new State(false,null,null,true):new State(state.hidden(),null));
            MobileLite.refreshMode();
    }
    private void apply(){
        try {
            savePreset(now,target,state,smooth,false);
            onClose();
        }catch(Exception|LinkageError e){
            error=label("更改未完全保存。请核对视频设置。","Check video settings. Some changes could not be saved.");
            refresh();
        }
    }
    @Override protected void init(){
        w=Math.min(354,width-26);left=(width-w)/2;y=(height-127)/2+8;
        y=Math.clamp(y,37,Math.max(37,height-139));
        int row=Math.min(height-48,y+87);
        try {
            state=read(record());now=current();
            boolean restore=state.original()!=null;
            if(restore)smooth=state.extra()!=null;
            target=restore?state.original().restore(now,smooth?state.original().smooth():state.original().light()):(smooth?now.smooth():now.light());
            int half=(w-5)/2;
            var apply=addRenderableWidget(Button.builder(restore?label("恢复原设置","Restore settings"):smooth?label("启用流畅","Apply Smooth"):label("启用轻量模式","Enable Lite mode"),
                b->apply()).bounds(left,row,half,19).build());
            apply.active=restore||smooth||!now.equals(target);
            addRenderableWidget(Button.builder(state.hidden()?label("允许主菜单推荐","Show suggestion"):label("不再提示","Don't suggest again"),b->{
                try{write(record(),state,new State(!state.hidden(),state.original(),state.extra(),state.original()!=null&&state.automatic()));onClose();}
                catch(Exception ignored){error=label("无法记录推荐偏好","Could not save preference");refresh();}
            }).bounds(left+half+5,row,w-half-5,19).build());
            if(!restore)addRenderableWidget(Button.builder(smooth?label("普通轻量","Lite mode"):label("流畅优先","Smooth mode"),
                b->{smooth=!smooth;error=null;refresh();}).bounds(left,row+24,half,19).build());
        }catch(Exception invalid){
            state=null;error=label("配置不可读，已保留现有设置","Could not read the profile. No changes made.");
        }
        int span=state!=null&&state.original()==null?(w-5)/2:w;
        addRenderableWidget(Button.builder(label("返回","Back"),b->onClose()).bounds(left+w-span,row+24,span,19).build());
    }
    @Override public void renderBackground(GuiGraphics g,int x,int y,float t){MenuTheme.draw(g,this,x,y);}
    private void line(GuiGraphics g,Component c,int at,int ink,float scale){
        var p=g.pose();p.pushPose();p.translate(width/2f,at,0);
        float size=Math.min(scale,(w-2f)/Math.max(1,font.width(c)));
        p.scale(size,size,1);g.drawString(font,c,-font.width(c)/2,0,ink,false);p.popPose();
    }
    private Component particle(int n){return switch(n){case 0->label("全部","All");case 1->label("减少","Reduced");default->label("最少","Minimal");};}
    @Override public void render(GuiGraphics g,int x,int yy,float t){
        super.render(g,x,yy,t);
        line(g,smooth?label("流畅优先","Smooth mode"):title,y,MenuTheme.textColor(),1.4f);
        if(state!=null){
            boolean restore=state.original()!=null;
            Component hint=restore?label("保留你后来修改的值","Later manual changes will be kept")
                :label("近景视距缩短，粒子减少，群系颜色过渡变窄","Less terrain and fewer particles. Sharper biome edges.");
            line(g,smooth&&!restore?label("关闭光影、云和实体阴影，减少地形和粒子","Shaders, clouds and shadows off. Less terrain and particles."):hint,y+19,MenuTheme.textColor(),1);
            String a=now.view()+" → "+target.view(),b=now.rate()+" → "+target.rate();
            String c=now.blend()+" → "+target.blend();
            String d=particle(now.particles()).getString()+" → "+particle(target.particles()).getString();
            line(g,label("视距 "+a+" 区块     帧率上限 "+b,"View "+a+" chunks     FPS limit "+b),y+34,MenuTheme.controlColor(),1);
            line(g,label("群系混合半径 "+c+"     粒子 "+d,"Biome blend "+c+"     Particles "+d),y+47,MenuTheme.controlColor(),1);
            line(g,smooth?(restore?label("恢复原光影、远景与地图刷新频率","Restore shaders, DH and map refresh intervals."):label("暂停远景绘制与同步，地图自动刷新合并至 30 秒","DH off. Map updates batched every 30 seconds.")):label("地图和远景同步保持原设置","Map and DH sync settings stay unchanged"),y+60,MenuTheme.textColor(),1);
            if(error==null)line(g,label("仅本实例，可从主菜单的选项中恢复","This instance only. Restore via Options on the title screen."),y+73,MenuTheme.textColor(),.88f);
        }
        if(error!=null)line(g,error,y+73,MenuTheme.controlColor(),1);
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/mobile-lite
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/mobile-lite/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
