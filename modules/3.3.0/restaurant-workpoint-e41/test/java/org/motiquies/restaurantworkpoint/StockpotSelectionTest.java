package org.motiquies.restaurantworkpoint;
import java.util.*;import java.nio.file.*;import java.util.zip.ZipFile;import java.lang.reflect.*;
import org.objectweb.asm.*;import org.objectweb.asm.tree.*;
import net.minecraft.core.*;import net.minecraft.server.level.*;import net.minecraft.world.entity.ai.village.poi.*;
import com.github.tartaricacid.touhoulittlemaid.entity.passive.EntityMaid;
import com.github.ysbbbbbb.kaleidoscopecookery.init.ModPoi;
import com.mastermarisa.maid_restaurant.utils.BlockUsageManager;
import com.mastermarisa.maid_restaurant.config.RestaurantConfig;
/** Exact selector method/lambdas from pinned original or full Mixin-transformed bytes; tiny headless boundaries. */
public final class StockpotSelectionTest {
 static final String TARGET="com.mastermarisa.maid_restaurant.cooktask.StockpotCookTask";
 static int checks,failures;static Object selector;static Method search;
 static void check(boolean b,String label){checks++;if(!b){failures++;System.err.println("FAIL "+label);}}
 static byte[] original()throws Exception{try(var z=new ZipFile(System.getProperty("restaurant.jar"))){return z.getInputStream(z.getEntry(TARGET.replace('.','/')+".class")).readAllBytes();}}
 static byte[] selectorView(byte[] bytes){var c=new ClassNode();new ClassReader(bytes).accept(c,0);c.interfaces.clear();c.methods.removeIf(m->!m.name.equals("<init>")&&!m.name.equals("<clinit>")&&!m.name.contains("searchWorkBlock")&&!m.name.contains("motiquies"));var w=new ClassWriter(0);c.accept(w);return w.toByteArray();}
 static class Loader extends ClassLoader{Loader(){super(StockpotSelectionTest.class.getClassLoader());}Class<?> define(byte[] b){return defineClass(TARGET,b,0,b.length);}}
 static BlockPos near=new BlockPos(2,5,0),far=new BlockPos(8,5,0);
 static BlockPos chair(BlockPos p){return p.below().relative(Direction.SOUTH);}
 static ServerLevel world(){BlockUsageManager.users.clear();var w=new ServerLevel();for(var p:List.of(near,far)){w.poi.entries.add(new PoiRecord(p,()->ModPoi.STOCKPOT.get()));w.stools.add(chair(p));}return w;}
 static BlockPos run(ServerLevel w,EntityMaid m)throws Exception{var before=new HashMap<>(BlockUsageManager.users);var result=(BlockPos)search.invoke(selector,w,m,1,2);check(before.equals(BlockUsageManager.users),"native usage ownership state must be read-only");return result;}
 static void same(Object actual,Object expected,String label){check(Objects.equals(actual,expected),label+" expected="+expected+" actual="+actual);}
 public static void main(String[] args)throws Exception{
  boolean candidate=args[0].equals("candidate");byte[] full=candidate?Files.readAllBytes(Path.of(args[1],TARGET.replace('.','/')+".class")):original();var c=new Loader().define(selectorView(full));selector=c.getConstructor().newInstance();search=c.getMethod("searchWorkBlock",ServerLevel.class,EntityMaid.class,int.class,int.class);
  for(boolean sit:List.of(false,true)){RestaurantConfig.sit=sit;String mode=" sit="+sit;var maid=new EntityMaid();var other=new EntityMaid();var w=world();w.occupants.put(chair(near),List.of(other));same(run(w,maid),far,"nearest occupied must skip to farther available"+mode);
   w=world();same(run(w,maid),near,"nearest free retained"+mode);
   w=world();w.occupants.put(chair(near),List.of(maid));same(run(w,maid),near,"self-only chair retained"+mode);
   w=world();w.occupants.put(chair(near),List.of(maid,other));same(run(w,maid),far,"multiple occupants including self rejected"+mode);
   w=world();w.stools.remove(chair(near));same(run(w,maid),far,"non-SIT nearest cannot shadow available farther"+mode);
   w=world();w.occupants.put(chair(near),List.of(other));w.occupants.put(chair(far),List.of(other));same(run(w,maid),null,"all chairs blocked"+mode);
   w=world();w.stools.clear();same(run(w,maid),null,"no chairs"+mode);
   w=world();BlockUsageManager.users.put(near,1);same(run(w,maid),far,"native usage false stays false even for self/free chair"+mode);for(Direction d:Direction.values())check(!w.blockPositions.contains(near.below().relative(d)),"original false short-circuits chair reads"+mode);
   w=world();BlockUsageManager.users.put(near,1);BlockUsageManager.users.put(far,1);same(run(w,maid),null,"native usage rejects all"+mode);check(w.blockReads==0&&w.chunks.checks==0,"native false means zero new world/chunk reads"+mode);
   for(Direction d:Direction.values()){w=world();w.stools.clear();w.stools.add(near.below().relative(d));same(run(w,maid),near,"native four directions "+d+mode);}
   w=world();maid.radius=4;w.occupants.put(chair(near),List.of(other));same(run(w,maid),null,"native radius cannot expand"+mode);check(w.poi.queriedRadius==4&&w.poi.queriedCenter==maid.brain,"POI radius/search center preserved"+mode);maid.radius=64;
   w=world();var nonstock=new BlockPos(1,5,0);w.poi.entries.add(0,new PoiRecord(nonstock,()->new PoiType()));w.stools.add(chair(nonstock));same(run(w,maid),near,"native non-stockpot POI predicate preserved"+mode);
   w=world();Collections.reverse(w.poi.entries);same(run(w,maid),near,"nearest comparator retained rather than first eligible"+mode);
   w=world();w.poi.entries.clear();same(run(w,maid),null,"empty POI stream"+mode);
  }
  var w=world();var m=new EntityMaid();var distant=new BlockPos(33,5,0);w.poi.entries.set(1,new PoiRecord(distant,()->ModPoi.STOCKPOT.get()));w.stools.add(chair(distant));w.chunks.unloaded.add("0,0");same(run(w,m),distant,"unloaded nearest rejected without loading or block read");check(w.blockPositions.stream().noneMatch(p->w.chunks.unloaded.contains((p.x>>4)+","+(p.z>>4))),"unloaded chunk never dereferenced");
  System.out.println((candidate?"CANDIDATE":"PINNED ORIGINAL")+" checks="+checks+" failures="+failures+"; headless selector only, both config values, no game");if(failures>0)System.exit(1);
 }
}
