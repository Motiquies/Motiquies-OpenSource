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
    static volatile boolean hasVideoPage;
    static boolean mobile(){return onAndroid;}
    private static volatile boolean smoothActive,batchHints;
    public static boolean batchHints(){return batchHints;}
    private static boolean checked;
    private static volatile boolean onAndroid,skipSession;
    public static void endDhSession(){skipSession=false;}
    public static boolean skippingDh(){return skipSession;}
    public static boolean beginDhSession(){
        skipSession=false;
        if(!onAndroid||!smoothActive)return false;
        var game=Minecraft.getInstance();
        if(game==null||game.hasSingleplayerServer())return false;
        var cfg=Smooth.read();
        skipSession=LiteProfile.suspendRemote(onAndroid,smoothActive,Runtime.getRuntime().maxMemory(),
            game.hasSingleplayerServer(),cfg.dh()==Smooth.preset().dh(),
            !cfg.terrain()&&!cfg.generate()&&!cfg.live()&&!cfg.sync());
        if(skipSession)System.getLogger("MobileLite").log(System.Logger.Level.INFO,"Skipping multiplayer DH world for low heap");
        return skipSession;
    }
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
                    : state.restoreMobile(before);
            LiteScreen.savePreset(before,target,state,true,true);
            System.getLogger("MobileLite").log(System.Logger.Level.INFO,"Automatic profile "+decision+" at title. Check Video Settings > Motiquies > Performance.");
        }catch(Exception|LinkageError failure){
            System.getLogger("MobileLite").log(System.Logger.Level.WARNING,"Could not finish automatic Smooth mode. Check performance settings.",failure);
        }
    }
    public static boolean smoothActive(){return smoothActive;}
    static void refreshMode(){
        try {
            var state=LiteProfile.read(profileFile());
            boolean preset=onAndroid&&state.extra()!=null&&state.mask()==0;
            smoothActive=preset||(state.mask()&LiteProfile.DH_DRAW)!=0;
            batchHints=preset||(state.mask()&LiteProfile.MAP_HINTS)!=0;
        } catch(java.io.IOException ex){smoothActive=batchHints=false;}
    }
    public MobileLite() {
        if(LiteProfile.android(System.getProperty("os.name",""),System.getProperty("os.version",""),
                System.getProperty("java.runtime.name",""),System.getProperty("java.home",""),System::getenv)){
            onAndroid=true;
        }
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST,MobileLite::init);
    }
    static Path record(){return FMLPaths.CONFIGDIR.get().resolve("motiquies-mobile-lite.txt");}
    static Path profileFile(){return onAndroid?record():FMLPaths.CONFIGDIR.get().resolve("motiquies-desktop-lite.txt");}
    static Component label(String zh,String en){
        String lang=Minecraft.getInstance().getLanguageManager().getSelected();
        return Component.literal(lang.startsWith("zh_")||lang.equals("lzh")?zh:en);
    }
    private static void init(ScreenEvent.Init.Post e){
        var mc=Minecraft.getInstance();var parent=e.getScreen();
        boolean home=parent instanceof TitleScreen;
        if(home){if(onAndroid)firstTitle(mc);refreshMode();}
        if(hasVideoPage||mc.level!=null||!(parent instanceof OptionsScreen)||parent.width<290||parent.height<180)return;
        var box=LiteProfile.placement(false,parent.width,parent.height);
        var button=Button.builder(label("性能优化","Performance"),
            ignored->mc.setScreen(new PerformanceScreen(parent,false))).bounds(box.x(),box.y(),box.width(),box.height()).build();
        button.setTooltip(Tooltip.create(label("切换模式或恢复原设置","Change profile or restore settings")));
        e.addListener(button);
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
