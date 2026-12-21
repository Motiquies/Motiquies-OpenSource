package org.motiquies.mobilelite;
import java.io.IOException;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.neoforged.fml.loading.FMLPaths;
import org.motiquies.menus.MenuTheme;
import static org.motiquies.mobilelite.MobileLite.*;
import static org.motiquies.mobilelite.LiteProfile.*;

final class PerformanceScreen extends Screen {
    private final Screen parent;
    private final boolean sodium;
    private State state;
    private Values before;
    private Extras effects;
    private int mode=-1,top,w,limit,mask;
    private Component warning;
    PerformanceScreen(Screen parent,boolean sodium) {
        super(label("性能优化","Performance"));
        this.parent=parent;this.sodium=sodium;
    }
    private int active(){
        if(state==null||state.original()==null)return 0;
        return state.mask()!=0?3:state.extra()==null?1:2;
    }
    private Component name(int i){
        return switch(i){
            case 1->label("轻量","Lite");
            case 2->label("流畅优先","Smooth");
            case 3->label("自选","Custom");
            default->label("原设置","Original");
        };
    }
    private boolean online(){return minecraft.level!=null||minecraft.getConnection()!=null;}
    private boolean pending(){return sodium&&VideoHub.pending();}
    private boolean changed(){return state!=null&&(active()!=mode||mode==3&&mask!=state.mask());}
    private boolean canApply(){return state!=null&&!online()&&!pending()&&(mode!=3||mask!=0)&&(changed()||limit!=0);}
    private Values base(){
        if(active()==0)return before;
        var v=state.original();
        return active()==3?v.restore(before,selected(v,state.mask(),mobile())):
               mobile()?state.restoreMobile(before):v.restore(before,v.desktop());
    }
    private void save(){
        if(!canApply())return;
        State next=state;
        boolean recorded=false,applying=false;
        try{
            if(!state.equals(read(profileFile()))||!before.equals(LiteScreen.current())||!effects.equals(Smooth.read()))
                throw new IOException("Settings changed");
            var target=before.limit(limit);
            var targetFx=effects;
            if(changed()){
                var v=base();
                var e=state.undoExtras(effects,Smooth.preset());
                next=switch(mode){
                    case 1->new State(true,v);
                    case 2->new State(true,v,e);
                    case 3->State.custom(v,e,mask);
                    default->new State(true,null);
                };
                target=switch(mode){
                    case 1->mobile()?v.light():v.desktop();
                    case 2->v.smooth();
                    case 3->selected(v,mask,mobile());
                    default->v;
                };
                target=target.limit(limit);
                targetFx=mode==2?Smooth.preset():mode==3?selected(e,mask,Smooth.preset()):e;
                write(profileFile(),state,next);recorded=true;
                refreshMode();
            }
            applying=true;
            LiteScreen.change(before,target);
            if(!targetFx.equals(effects))Smooth.change(effects,targetFx);
            if(!target.equals(LiteScreen.current()))throw new IOException("Not applied");
            if(!target.equals(before))verifySaved(FMLPaths.GAMEDIR.get().resolve("options.txt"),target);
            if(sodium)VideoHub.reload();
            onClose();
        }catch(Exception|LinkageError error){
            warning=label("设置未保存，请重新确认","Settings not saved. Please check again.");
            if(recorded||applying){
                try{
                    LiteScreen.change(LiteScreen.current(),before);
                    Smooth.change(Smooth.read(),effects);
                    if(recorded)write(profileFile(),next,state);
                    refreshMode();if(sodium)VideoHub.reload();
                }catch(Exception|LinkageError failure){warning=label("未能完整还原，请核对视频设置","Check video settings. Recovery incomplete.");}
            }
            mode=-1;limit=0;rebuildWidgets();
        }
    }
    @Override public void onClose(){minecraft.setScreen(parent);}
    private Button button(int x,int y,int width,Component text,Runnable run){
        return addRenderableWidget(Button.builder(text,b->run.run()).bounds(x,y,width,19).build());
    }
    private Component option(int id){
        return switch(id){
            case VIEW_CUT->mobile()?label("视距至多 4","View up to 4"):label("视距至多 8","View up to 8");
            case BLEND_CUT->label("减少群系混合","Less blending");
            case FX_CUT->label("减少粒子","Fewer particles");
            case CLOUDS->label("关闭云","No clouds");
            case SHADOWS->label("关实体阴影","No shadows");
            case SHADERS->label("关闭光影","No shaders");
            case DH_DRAW->label("关 DH 绘制","No DH draw");
            case DH_SYNC->label("暂停远景同步","Pause DH sync");
            default->label("地图合并刷新","Batch map hints");
        };
    }
    @Override protected void init(){
        if(mode<0){
            try{
                state=read(profileFile());before=LiteScreen.current();effects=Smooth.read();
                if(!mobile()&&state.mask()==0&&(state.extra()!=null||state.automatic()))throw new IOException("Wrong profile");
                mask=state.mask();
            }catch(Exception|LinkageError bad){
                state=null;warning=label("无法读取设置，已保留原记录","Cannot read settings. Your file is unchanged.");
            }
            mode=active();
        }
        w=Math.min(360,width-16);
        int x=(width-w)/2,n=mobile()?4:3,col=(w-4*(n-1))/n;
        top=Math.max(1,(height-172)/2);
        for(int i=0;i<n;i++){
            int choice=i==n-1?3:i;
            button(x+i*(col+4),top+29,col,name(choice),()->{mode=choice;rebuildWidgets();}).active=mode!=choice;
        }
        if(mode==3){
            int third=(w-8)/3;
            for(int j=0;j<9;j++){
                int bit=1<<j;
                var label=Component.literal((mask&bit)!=0?"[+] ":"[  ] ").append(option(bit));
                button(x+(j%3)*(third+4),top+52+22*(j/3),third,label,()->{mask^=bit;rebuildWidgets();});
            }
        }
        int half=(w-4)/2;
        if(before!=null&&mobile()){
            int kept=changed()?base().rate():before.rate();
            Component cap=limit!=0?label("上限 "+limit+" 帧","Limit "+limit+" FPS"):
                kept!=before.rate()?label("恢复原上限 "+kept,"Restore cap "+kept):label("保留当前上限 "+kept,"Keep cap "+kept);
            button(x,top+129,half,cap,()->{limit=nextLimit(limit);rebuildWidgets();});
        }
        button(x,top+151,half,label("返回","Back"),this::onClose);
        button(x+half+4,top+151,half,mode==0&&active()!=0?label("恢复原设置","Restore"):label("应用","Apply"),this::save).active=canApply();
    }
    private void line(GuiGraphics g,Component text,int y,float scale){
        float s=Math.min(scale,(w-2f)/Math.max(1,font.width(text)));
        var pose=g.pose();pose.pushPose();pose.translate(width/2f,top+y,0);pose.scale(s,s,1);
        g.drawString(font,text,-font.width(text)/2,0,MenuTheme.textColor(),false);pose.popPose();
    }
    @Override public void renderBackground(GuiGraphics g,int x,int y,float t){MenuTheme.draw(g,this,x,y);}
    @Override public void render(GuiGraphics g,int x,int y,float t){
        super.render(g,x,y,t);
        line(g,title,0,1.3f);
        if(state!=null)line(g,label("当前使用  ","Current profile  ").copy().append(name(active())),16,1);
        if(mode==3)line(g,label("选中 "+Integer.bitCount(mask)+" 项，地图同步保留。合并刷新间隔 30 秒。",
           Integer.bitCount(mask)+" selected. Map sync stays on. Hint batching uses 30 s."),117,.92f);
        else{
            line(g,mode==0?label("恢复预设改动，保留后来手调的值","Restore preset changes. Keep later manual edits."):
                 mode==2?label("减少内存占用，保留地图同步","Reduce memory use and keep map sync"):
                 label("减少粒子和地形细节，保留光影与远景设置","Fewer particles, shorter view. Keep shader and DH settings."),65,1);
            if(mode!=0){
                line(g,!mobile()?label("视距最多 8 区块，帧率上限不变","Up to 8 chunks. FPS limit unchanged."):
                    mode==2?label("视距最多 4 区块，帧率可单独调整","Up to 4 chunks. FPS cap is independent."):
                    label("视距最多 5 区块，帧率可单独调整","Up to 5 chunks. FPS cap is independent."),82,1);
                line(g,mode==2?label("关闭光影、云、实体阴影及 DH 远景与同步","Shaders, clouds, entity shadows and DH rendering and sync off"):
                    label("群系混合半径最多 1，减少粒子","Biome blend up to 1. Fewer particles."),99,.92f);
            }
        }
        Component msg=warning;
        if(msg==null&&online())msg=label("请先退出世界","Leave world first");
        if(msg==null&&pending())msg=label("请先应用或撤销视频改动","Apply or undo video edits");
        if(msg!=null){
            int half=(w-4)/2;
            float s=Math.min(.94f,(half-4f)/Math.max(1,font.width(msg)));
            var p=g.pose();p.pushPose();p.translate(width/2f+half/2f,top+134,0);p.scale(s,s,1);
            g.drawString(font,msg,-font.width(msg)/2,0,MenuTheme.textColor(),false);p.popPose();
        }
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
