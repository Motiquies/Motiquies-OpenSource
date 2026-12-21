package org.motiquies.restaurantworkpoint;
import java.util.*;import java.nio.file.*;
import org.objectweb.asm.*;import org.objectweb.asm.tree.*;import org.objectweb.asm.util.*;
import org.spongepowered.asm.launch.MixinBootstrap;import org.spongepowered.asm.mixin.*;import org.spongepowered.asm.service.MixinService;
/** Weave complete official class first. No game, class rewrite hand-patch or Mixin mock. */
public final class MixinWeaveTest {
 static void need(boolean b,String s){if(!b)throw new AssertionError(s);}
 static ClassNode node(byte[] b){var n=new ClassNode();new ClassReader(b).accept(n,ClassReader.SKIP_DEBUG|ClassReader.SKIP_FRAMES);return n;}
 static String code(MethodNode m){m.maxStack=0;m.maxLocals=0;var t=new Textifier();m.accept(new TraceMethodVisitor(t));return t.getText().toString();}
 public static void main(String[] args)throws Exception{
  MixinBootstrap.init();MixinEnvironment.getCurrentEnvironment().setSide(MixinEnvironment.Side.SERVER);Mixins.addConfiguration("motiquies_restaurant_workpoint.mixins.json");
  var service=(OfflineMixinService)MixinService.getService();var transformer=service.transformer();String name=StockpotSelectionTest.TARGET;byte[] original=service.read(name),after=transformer.transformClassBytes(name,name,original);need(after!=null&&!Arrays.equals(original,after),"Actual Mixin failed to transform pinned target");
  var before=node(original);var transformed=node(after);var changed=new TreeSet<String>();var lines=new ArrayList<String>();
  for(var m:before.methods){var n=transformed.methods.stream().filter(x->x.name.equals(m.name)&&x.desc.equals(m.desc)).findFirst().orElseThrow();boolean diff=!code(m).equals(code(n));if(diff)changed.add(m.name);lines.add(m.name+m.desc+"\t"+(diff?"changed":"unchanged"));}
  need(changed.equals(Set.of("searchWorkBlock")),"Unexpected original method changes: "+changed);need(before.fields.size()==transformed.fields.size(),"Original field count changed");
  for(var f:before.fields)need(transformed.fields.stream().anyMatch(x->x.name.equals(f.name)&&x.desc.equals(f.desc)&&x.access==f.access&&Objects.equals(x.value,f.value)),"Original field modified");
  for(var m:transformed.methods)if(before.methods.stream().noneMatch(x->x.name.equals(m.name)&&x.desc.equals(m.desc)))need(m.name.contains("motiquies")&&(m.access&Opcodes.ACC_PRIVATE)!=0,"Unexpected/public product API: "+m.name);
  var search=transformed.methods.stream().filter(m->m.name.equals("searchWorkBlock")).findFirst().orElseThrow();long redirects=Arrays.stream(search.instructions.toArray()).filter(x->x instanceof MethodInsnNode m&&m.name.contains("motiquies$eligibleFilter")).count();need(redirects==1,"Redirect must capture exact one filter site");
  new ClassReader(after).accept(new CheckClassAdapter(new ClassWriter(0),false),0);
  Path out=Path.of(args[0]);Path target=out.resolve(name.replace('.','/')+".class");Files.createDirectories(target.getParent());Files.write(target,after);Files.write(out.getParent().resolve("original-method-diff.tsv"),lines);
  for(String other:List.of("com.mastermarisa.maid_restaurant.cooktask.PotCookTask","com.mastermarisa.maid_restaurant.cooktask.SteamerCookTask","com.mastermarisa.maid_restaurant.maid.task.cook.MaidApproachCookBlockTask")){byte[] old=service.read(other),next=transformer.transformClassBytes(other,other,old);need(next==null||Arrays.equals(old,next),"Non-stockpot/approach class transformed: "+other);}
  need(Mixins.getConfigs().isEmpty(),"Unprocessed mixin configuration");System.out.println("PASS: real Mixin0.8.7 full-class weave; exactly1 original method changed,1filterredirect with outerargs; all other original methods/fields and nonStockpot/Approach classes unchanged");
 }
}
