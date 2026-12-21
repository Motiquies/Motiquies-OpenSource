package moe.motiquies.framepacing.mix;

import net.minecraft.client.*;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.options.OptionsScreen;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.contents.TranslatableContents;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;

@Mixin(Minecraft.class)
abstract class Startup {
 @ModifyExpressionValue(method="addInitialScreens",at=@At(value="FIELD",target="Lnet/minecraft/client/Options;onboardAccessibility:Z"))
 private boolean mq$skipWelcome(boolean original){return false;}
}

@Mixin(targets="org.motiquies.client.ClientMigrationMod",remap=false)
abstract class ManualMigration {
 @ModifyExpressionValue(method="tick",at=@At(value="FIELD",target="Lorg/motiquies/client/ClientMigrationMod;showIntro:Z",opcode=180))
 private boolean mq$manualOnly(boolean original){return false;}
}

@Mixin(TitleScreen.class)
abstract class UnifiedFade {
 @Shadow private boolean fading;
 // The loading overlay already fades away over the incoming screen.
 @Inject(method="render",at=@At("HEAD"))
 private void mq$oneFade(CallbackInfo c){
    if(fading && MenuTheme.active((TitleScreen)(Object)this)) fading=false;
 }
}

@Mixin(OptionsScreen.class)
abstract class Footer {
 @Inject(method="repositionElements",at=@At("TAIL"))
 private void mq$align(CallbackInfo c){
    OptionsScreen s=(OptionsScreen)(Object)this;
    Button migrate=null,updates=null,done=null;
    for(var child:s.children()){
      if(child instanceof Button b && b.getMessage().getContents() instanceof TranslatableContents t){
        switch(t.getKey()){
         case "gui.done" -> done=b;
         case "screen.motiquies_menus.migration" -> migrate=b;
         case "screen.motiquies_menus.auto_on","screen.motiquies_menus.auto_off","screen.motiquies_menus.auto_error" -> updates=b;
        }
      }
    }
    if(done==null||updates==null)return;
    for(var x:s.children())if(x instanceof Button b && (b.getMessage().getString().equals("提前下载地图")||b.getMessage().getString().equals("Preload map"))&&b.getY()==done.getY()){int w=(Math.min(310,s.width-10)-15)/4;int left=(s.width-w*4-15)/2;int y=done.getY(),h=done.getHeight();if(migrate!=null)migrate.setRectangle(w,h,left,y);updates.setRectangle(w,h,left+w+5,y);b.setRectangle(w,h,left+2*(w+5),y);done.setRectangle(w,h,left+3*(w+5),y);return;} int count=migrate==null?2:3;
    int w=(Math.min(310,s.width-10)-10)/3, x=(s.width-(w+5)*count+5)/2;
    int y=done.getY(),h=done.getHeight();
    if(migrate!=null){migrate.setRectangle(w,h,x,y);x+=w+5;}
    updates.setRectangle(w,h,x,y);
    done.setRectangle(w,h,x+w+5,y);
 }
}

