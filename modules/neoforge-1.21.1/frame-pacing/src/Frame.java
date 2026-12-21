package moe.motiquies.framepacing;
import net.minecraft.client.Minecraft;
public final class Frame {
 public static Runnable radar;
 public static boolean holding, ticked;
 public static int credit, depth;
 public static boolean ready(Minecraft mc){
   return mc.isSameThread() && mc.level!=null && mc.player!=null && mc.screen==null && mc.getOverlay()==null && !mc.isPaused();
 }
 public static void flushRadar(){
   Runnable task=radar;radar=null;if(task!=null)task.run();
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
