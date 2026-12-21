package org.motiquies.menus;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.ConfirmLinkScreen;
import net.minecraft.network.chat.Component;

final class UpdateScreen extends Screen {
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
    private void center(GuiGraphics g,Component c,int y){g.drawString(font,c,(width-font.width(c))/2,y,MenuTheme.controlColor(),false);}
    public void onClose(){minecraft.setScreen(previous);}
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
