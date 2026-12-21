package moe.motiquies.framepacing.mix;
import moe.motiquies.framepacing.Tuning;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import moe.motiquies.framepacing.Frame;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import xaero.hud.minimap.radar.state.RadarStateUpdater;
@Mixin(targets="xaero.hud.minimap.radar.RadarSession",remap=false)
abstract class RadarShift {
 @Redirect(method="update",at=@At(value="INVOKE",target="Lxaero/hud/minimap/radar/state/RadarStateUpdater;update(Lnet/minecraft/client/multiplayer/ClientLevel;Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/entity/player/Player;)V"),require=1,remap=false)
 private void mqRadar(RadarStateUpdater u,ClientLevel w,Entity camera,Player pl){
  if(!Tuning.RADAR.on){u.update(w,camera,pl);return;} Minecraft mc=Minecraft.getInstance();
  if(!Frame.ready(mc)||mc.level!=w||mc.player!=pl||camera!=mc.getCameraEntity()||mc.screen!=null){moe.motiquies.framepacing.RadarMemo.scan(u,w,camera,pl);return;}
  Frame.flushRadar();
  Frame.radar=()->{if(mc.level==w&&mc.player==pl&&mc.getCameraEntity()==camera)moe.motiquies.framepacing.RadarMemo.scan(u,w,camera,pl);};
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
