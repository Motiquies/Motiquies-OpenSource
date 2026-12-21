package moe.motiquies.framepacing;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import xaero.hud.minimap.radar.state.RadarStateUpdater;
import io.redspace.ironsspellbooks.registries.ItemRegistry;
public final class RadarMemo {
 private static Player viewer;
 private static Object item;
 private static Boolean cached;
 public static void scan(RadarStateUpdater radar,ClientLevel w,Entity camera,Player pl){
  if(!Frame.ready(Minecraft.getInstance())||viewer!=null||pl==null){radar.update(w,camera,pl);return;}
  viewer=pl;
  try{item=ItemRegistry.INVISIBILITY_RING.get();radar.update(w,camera,pl);}
  finally{viewer=null;item=null;cached=null;}
 }
 public static boolean applies(Object it,LivingEntity who){
  return viewer!=null && viewer==who && item==it && Minecraft.getInstance().isSameThread();
 }
 public static Boolean lookup(){return cached;}
 public static void remember(boolean b){cached=b;}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
