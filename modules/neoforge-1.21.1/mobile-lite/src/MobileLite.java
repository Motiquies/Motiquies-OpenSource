package org.motiquies.mobilelite;

import java.nio.file.Path;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.options.OptionsScreen;
import net.minecraft.network.chat.Component;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.common.NeoForge;

@Mod(value="motiquies_mobile_lite",dist=Dist.CLIENT)
public final class MobileLite {
    private static volatile boolean smoothActive;
    private static boolean checked;
    private static void firstTitle(Minecraft game){
        if(checked||game.level!=null||game.getConnection()!=null)return;
        checked=true;
        try {
            long heap=Runtime.getRuntime().maxMemory();
            var state=LiteProfile.read(record());
            var decision=LiteProfile.choose(state,java.nio.file.Files.notExists(record(),java.nio.file.LinkOption.NOFOLLOW_LINKS),heap);
            if(decision==LiteProfile.Decision.KEEP)return;
            var before=LiteScreen.current();
            var target=decision==LiteProfile.Decision.APPLY ? before.smooth()
                    : state.original().restore(before,state.original().smooth());
            LiteScreen.savePreset(before,target,state,true,true);
            System.getLogger("MobileLite").log(System.Logger.Level.INFO,"Automatic profile "+decision+" at title. Check Options > Lite mode.");
        }catch(Exception|LinkageError failure){
            System.getLogger("MobileLite").log(System.Logger.Level.WARNING,"Could not finish automatic Smooth mode. Check Lite mode settings.",failure);
        }
    }
    public static boolean smoothActive(){return smoothActive;}
    static void refreshMode(){
        try { smoothActive=LiteProfile.read(record()).extra()!=null; }
        catch(java.io.IOException ex){smoothActive=false;}
    }
    public MobileLite() {
        if(LiteProfile.android(System.getProperty("os.name",""),System.getProperty("os.version",""),
                System.getProperty("java.runtime.name",""),System.getProperty("java.home",""),System::getenv))
            NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST,MobileLite::init);
    }
    static Path record(){return FMLPaths.CONFIGDIR.get().resolve("motiquies-mobile-lite.txt");}
    static Component label(String zh,String en){
        String lang=Minecraft.getInstance().getLanguageManager().getSelected();
        return Component.literal(lang.startsWith("zh_")||lang.equals("lzh")?zh:en);
    }
    private static void init(ScreenEvent.Init.Post e){
        var mc=Minecraft.getInstance();var parent=e.getScreen();
        boolean home=parent instanceof TitleScreen;
        if(home){firstTitle(mc);refreshMode();}
        if(mc.level!=null||!home&&!(parent instanceof OptionsScreen)||parent.width<290||parent.height<180)return;
        var box=LiteProfile.placement(home,parent.width,parent.height);
        if(box.width()<64&&home)return;
        if(home){
            try {
                if(!LiteProfile.read(record()).offer(Runtime.getRuntime().maxMemory()))return;
            } catch(Exception ignored){return;}
        }
        var button=Button.builder(home?label("试试轻量模式","Try Lite mode"):label("轻量模式","Lite mode"),
            ignored->mc.setScreen(new LiteScreen(parent))).bounds(box.x(),box.y(),box.width(),box.height()).build();
        button.setTooltip(Tooltip.create(label("查看调整内容、恢复画质或关闭推荐","Preview, restore, or hide this suggestion")));
        e.addListener(button);
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/mobile-lite
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/mobile-lite/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
