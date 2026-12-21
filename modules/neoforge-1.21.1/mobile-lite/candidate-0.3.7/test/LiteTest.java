package org.motiquies.mobilelite;
import static org.motiquies.mobilelite.LiteProfile.*;
import java.io.IOException;
import java.nio.file.*;
import java.util.UUID;

public class LiteTest {
    private static int assertions;
    static void ok(boolean b){if(!b)throw new AssertionError();assertions++;}
    interface Action {void run()throws IOException;}
    static void rejects(Action a){try{a.run();throw new AssertionError();}catch(IOException good){assertions++;}}
    static boolean autoSmooth(Path f,long heap)throws IOException{
        try{return choose(read(f),Files.notExists(f),heap)==Decision.APPLY;}
        catch(IOException malformed){return false;}
    }
    public static void main(String[] args)throws Exception{
        for(int view:new int[]{2,4,8,12,32,64})for(int rate:new int[]{30,60,90,144,260})
        for(int blend:new int[]{0,1,3,7})for(int fx=0;fx<=2;fx++){
            var before=new Values(view,rate,blend,fx);
            var preset=before.desktop();
            ok(preset.rate()==rate && preset.view()<=view && preset.blend()<=blend && preset.particles()>=fx);
            ok(before.restore(preset,preset).equals(before));
            ok(before.restore(new Values(11,75,4,0),preset).equals(new Values(11,75,4,0)));
        }
        ok(!android("Windows 11","Android-14","Android","/data/user/0/a",k->"set"));
        ok(!android("Mac OS X","16","OpenJDK","/Users/abc",k->"set"));
        ok(!android("Linux","6.1.0-android","OpenJDK","/opt/java",k->null));
        ok(android("Linux","Android-14","OpenJDK","/system",k->null));
        ok(android("Linux","6","OpenJDK","/data/user/0/app/java",k->"ZALITH_RENDERER_ID".equals(k)?"id":null));
        ok(android("Android","6","OpenJDK","",k->null));
        for(int mask=0;mask<32;mask++){
            for(long heap:new long[]{-1,0,3072L<<20,3584L<<20,(3584L<<20)+1,4096L<<20}){
                boolean gate=suspendRemote((mask&1)!=0,(mask&2)!=0,heap,(mask&4)!=0,(mask&8)!=0,(mask&16)!=0);
                ok(gate==(mask==27&&(heap==(3072L<<20)||heap==(3584L<<20))));
            }
        }
        for(int n:new int[]{Integer.MIN_VALUE,-1,0,256,193535,193536,193537,Integer.MAX_VALUE}){
            ok(TerrainMemory.capacity(n,false)==n);
            ok(TerrainMemory.capacity(n,true)==(n==193536?96768:n));
        }
        for(int mask=0;mask<32;mask++)for(long heap:new long[]{0,3072L<<20,3584L<<20,(3584L<<20)+1,4096L<<20}){
            boolean low=suspendRemote((mask&1)!=0,(mask&2)!=0,heap,(mask&4)!=0,(mask&8)!=0,(mask&16)!=0);
            ok(TerrainMemory.capacity(193536,low)==((mask==27&&(heap==3072L<<20||heap==3584L<<20))?96768:193536));
        }
        for(int regions=-1;regions<=257;regions++){
            boolean previous=TerrainMemory.enter(regions);
            boolean expect=regions>=1 && regions<=64;
            ok(!previous);
            ok(TerrainMemory.sparseRegion()==expect);
            ok(TerrainMemory.capacity(193536,TerrainMemory.sparseRegion())==(expect?96768:193536));
            boolean nested=TerrainMemory.enter(190);
            try{ok(!TerrainMemory.sparseRegion());}
            finally{TerrainMemory.leave(nested);}
            ok(TerrainMemory.sparseRegion()==expect);
            TerrainMemory.leave(previous);
            ok(!TerrainMemory.sparseRegion());
        }
        State fresh=new State(false,null);
        ok(fresh.offer(4096L<<20));ok(!fresh.offer((4096L<<20)+1));ok(!fresh.offer(0));
        ok(!new State(true,null).offer(3000L<<20));
        var high=new Values(12,120,4,0);
        var low=new Values(3,20,0,2);
        ok(low.equals(low.light()));ok(high.light().equals(new Values(5,120,1,1)));
        ok(high.restore(high.light()).equals(high));
        ok(high.smooth().equals(new Values(4,120,0,2)));
        ok(low.smooth().equals(low));
        ok(high.restore(high.smooth(),high.smooth()).equals(high));
        ok(high.restore(low,high.smooth()).equals(new Values(3,20,4,0)));
        var off=new Extras(0,false,false,2,false,false,false,false);
        var fx=new Extras(2,true,true,0,true,true,true,true);
        rejects(()->State.decode("custom-v3 512 10 120 4 0 2 0 63"));
        rejects(()->State.decode("custom-v3 0 10 120 4 0 2 0 63"));
        for(int mask=1;mask<=ALL;mask++){
            var state=State.custom(high,fx,mask);
            ok(State.decode(state.encode()).equals(state));
            for(boolean phone:new boolean[]{true,false}){
                var q=selected(high,mask,phone);
                ok(q.rate()==120&&q.view()==((mask&VIEW_CUT)==0?12:phone?4:8));
                ok(q.particles()==((mask&FX_CUT)==0?0:phone?2:1));
                ok(q.blend()==((mask&BLEND_CUT)==0?4:phone?0:1));
                ok(high.restore(q.limit(60),q).equals(high.limit(60)));
            }
            var next=selected(fx,mask,off);
            ok(next.shaders()==((mask&SHADERS)==0)&&next.shadows()==((mask&SHADOWS)==0));
            ok(next.clouds()==((mask&CLOUDS)==0?2:0)&&next.dh()==((mask&DH_DRAW)==0?0:2));
            ok(next.sync()==((mask&DH_SYNC)==0)&&next.sync()==next.live()&&next.live()==next.generate()&&next.sync()==next.terrain());
            ok(state.undoExtras(next,off).equals(fx));
            ok(state.undoExtras(off,off).shaders()==((mask&SHADERS)!=0));
        }
        for(int c=0;c<3;c++)for(int m=0;m<3;m++)for(int i=0;i<64;i++){
            var x=new Extras(c,(i&1)>0,(i&2)>0,m,(i&4)>0,(i&8)>0,(i&16)>0,(i&32)>0);
            State both=new State(true,high,x);
            ok(State.decode(both.encode()).equals(both));
            ok(x.restore(off,off).equals(x));
            ok(off.restore(x,off).equals(x));
        }
        rejects(()->State.decode("smooth-v1 1 6 60 2 0 2 2 64"));
        rejects(()->State.decode("smooth-v1 1 6 60 2 0 -1 2 0"));
        rejects(()->State.decode("smooth-v1 1 6 60 2 0"));
        State legacy=State.decode("lite-v1 1 12 120 4 0");
        ok(legacy.restoreMobile(high.light().limit(40)).equals(high));
        ok(legacy.restoreMobile(high.light().limit(60)).rate()==60);
        ok(new State(true,high).restoreMobile(high.light().limit(40)).rate()==40);
        int pick=0;
        for(int expected:new int[]{30,40,60,90,120,0}){pick=nextLimit(pick);ok(pick==expected);}
        ok(high.restore(new Values(3,30,0,2)).equals(new Values(3,30,0,2)));
        ok(high.restore(new Values(5,30,0,1)).equals(new Values(12,30,0,0)));
        for(int r=2;r<=32;r++)for(int fps=10;fps<=260;fps+=10)for(int b=0;b<=7;b++)for(int p=0;p<=2;p++){
            var v=new Values(r,fps,b,p);var target=v.light();
            ok(v.restore(target).equals(v)&&target.light().equals(target));
            ok(target.view()<=r&&target.rate()==fps&&target.blend()<=b&&target.particles()>=p);
            ok(v.smooth().rate()==fps);
        }
        for(int w=290;w<=2000;w+=5)for(int h:new int[]{180,198,224,240,270,360,450,540,720}){
            int gutter=Math.clamp(Math.round(w*.06f),10,60);
            var home=placement(true,w,h);var opt=placement(false,w,h);
            ok(home.x()>=gutter+10+Math.min(220,Math.round(w*.52f))+7&&home.y()+home.height()<=h-46);
            ok(opt.y()+opt.height()<=32&&opt.x()+opt.width()<w-gutter-22&&opt.x()>w/2+20);
        }
        var auto=new State(true,high,off,true);
        var manual=new State(true,high,off);
        var reset=new State(false,null,null,true);
        for(var sample:new State[]{auto,manual,reset,fresh})ok(State.decode(sample.encode()).equals(sample));
        for(long h:new long[]{0,3072L<<20,3584L<<20,4096L<<20,8192L<<20}){
            ok(choose(manual,false,h)==Decision.KEEP);
            ok(choose(fresh,false,h)==Decision.KEEP);
            ok(choose(auto,false,h)==(h>(3584L<<20)?Decision.RESTORE:Decision.KEEP));
            ok(choose(reset,false,h)==(h>0&&h<=(3584L<<20)?Decision.APPLY:Decision.KEEP));
        }
        rejects(()->State.decode("auto-v1 1 4 40 0 2"));
        var f=Path.of("test-"+UUID.randomUUID()+".txt").toAbsolutePath();
        ok(read(f).equals(fresh)&&Files.notExists(f));
        ok(autoSmooth(f,3072L<<20));ok(autoSmooth(f,3584L<<20));ok(!autoSmooth(f,(3584L<<20)+1));ok(!autoSmooth(f,0));
        var saved=new State(true,high);write(f,fresh,saved);ok(read(f).equals(saved));ok(!read(f).offer(3072L<<20));
        ok(!autoSmooth(f,3072L<<20));
        rejects(()->write(f,fresh,fresh));ok(read(f).equals(saved));
        write(f,saved,new State(true,null));ok(read(f).hidden());ok(!autoSmooth(f,3072L<<20));write(f,read(f),fresh);ok(!autoSmooth(f,3072L<<20));
        Files.writeString(f,"unknown version");ok(!autoSmooth(f,3072L<<20));rejects(()->read(f));rejects(()->write(f,fresh,saved));ok(Files.readString(f).equals("unknown version"));
        var o=Path.of("sample-"+UUID.randomUUID()+".txt");Files.writeString(o,"renderDistance:5\nmaxFps:40\nbiomeBlendRadius:1\nparticles:1\nkey_key.inventory:key.keyboard.i\n");
        String content=Files.readString(o);verifySaved(o,high.light().limit(40));rejects(()->verifySaved(o,high));ok(Files.readString(o).equals(content));
        System.out.println("PASS: "+assertions+" assertions, profile limits/restoration, PC gate, mobile geometry, consent, malformed/stale state and saved options.");
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
