package org.motiquies.mobilelite;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.Locale;
import java.util.Map;
import java.util.function.Function;

final class LiteProfile {
    static final int VIEW=5, RATE=40, BLEND=1;
    record Values(int view,int rate,int blend,int particles) {
        Values {
            if(view<2||view>4096||rate<1||rate>2000||blend<0||blend>32||particles<0||particles>2)
                throw new IllegalArgumentException("Invalid video settings");
        }
        Values light(){
            return new Values(Math.min(VIEW,view),Math.min(RATE,rate),Math.min(BLEND,blend),Math.max(1,particles));
        }
        Values smooth(){return new Values(Math.min(view,4),Math.min(rate,RATE),0,2);}
        Values restore(Values now) {
            return restore(now,light());
        }
        Values restore(Values now,Values set) {
            return new Values(set.view!=view&&now.view==set.view?view:now.view,
                set.rate!=rate&&now.rate==set.rate?rate:now.rate,
                set.blend!=blend&&now.blend==set.blend?blend:now.blend,
                set.particles!=particles&&now.particles==set.particles?particles:now.particles);
        }
    }
    record Extras(int clouds,boolean shadows,boolean shaders,int dh,boolean terrain,boolean generate,boolean live,boolean sync){
        Extras{
            if(clouds<0||clouds>2||dh<0||dh>2)throw new IllegalArgumentException();
        }
        Extras restore(Extras now,Extras set){
            return new Extras(now.clouds==set.clouds?clouds:now.clouds,now.shadows||shadows,now.shaders||shaders,
                now.dh==set.dh?dh:now.dh,now.terrain||terrain,now.generate||generate,now.live||live,now.sync||sync);
        }
        String encode(){return clouds+" "+dh+" "+((shadows?1:0)|(shaders?2:0)|(terrain?4:0)|(generate?8:0)|(live?16:0)|(sync?32:0));}
        static Extras parse(String[] a){
            int b=Integer.parseInt(a[8]);
            if(b<0||b>63)throw new IllegalArgumentException();
            return new Extras(Integer.parseInt(a[6]),(b&1)!=0,(b&2)!=0,Integer.parseInt(a[7]),(b&4)!=0,(b&8)!=0,(b&16)!=0,(b&32)!=0);
        }
    }
    record State(boolean hidden,Values original,Extras extra,boolean automatic) {
        State(boolean hidden,Values original,Extras extra){this(hidden,original,extra,false);}
        State(boolean hidden,Values original){this(hidden,original,null);}
        State{if((original==null&&extra!=null)||(automatic&&original!=null&&extra==null))throw new IllegalArgumentException();}
        boolean offer(long heap) {return !hidden&&original==null&&heap>0&&heap<=4096L*1024*1024;}
        String encode() {
            String s=(automatic?"auto-v1 ":extra==null?"lite-v1 ":"smooth-v1 ")+(hidden?1:0);
            return original==null?s:s+" "+original.view+" "+original.rate+" "+original.blend+" "+original.particles+(extra==null?"":" "+extra.encode());
        }
        static State decode(String raw)throws IOException {
            String[] a=raw.split(" ",-1);
            boolean auto=a[0].equals("auto-v1");
            boolean normal=((a.length==2||a.length==6)&&a[0].equals("lite-v1"))||(auto&&a.length==2);
            boolean smooth=a.length==9&&(auto||a[0].equals("smooth-v1"));
            if(!(normal||smooth)||!(a[1].equals("0")||a[1].equals("1")))
                throw new IOException("Invalid mobile preference");
            try {
                return new State(a[1].equals("1"),a.length==2?null:new Values(Integer.parseInt(a[2]),
                    Integer.parseInt(a[3]),Integer.parseInt(a[4]),Integer.parseInt(a[5])),smooth?Extras.parse(a):null,auto);
            } catch(IllegalArgumentException invalid) {throw new IOException(invalid);}
        }
    }
    static boolean android(String os,String version,String runtime,String home,Function<String,String> env) {
        String name=os.toLowerCase(Locale.ROOT);
        if(name.startsWith("windows")||name.startsWith("mac")||name.contains("darwin"))return false;
        if(name.contains("android")||version.toLowerCase(Locale.ROOT).startsWith("android-")||
            runtime.toLowerCase(Locale.ROOT).contains("android"))return true;
        return (home.startsWith("/data/user/")||home.startsWith("/data/data/"))&&
            (env.apply("POJAV_NATIVEDIR")!=null||env.apply("ZALITH_VERSION_CODE")!=null||
             env.apply("ZALITH_RENDERER_ID")!=null||env.apply("MOD_ANDROID_RUNTIME")!=null);
    }
    record Bounds(int x,int y,int width,int height){}
    static Bounds placement(boolean home,int w,int h){
        int margin=Math.clamp(Math.round(w*.06f),10,60);
        if(!home)return new Bounds(w-margin-90,(Math.clamp(Math.round(w*.055f),27,32)-19)/2,62,19);
        int bh=Math.clamp(Math.round(h*.07f),14,21);
        int wMax=Math.min(110,w-2*margin-24-Math.min(220,Math.round(w*.52f)));
        return new Bounds(w-margin-5-wMax,h-Math.clamp(Math.round(h*.13f),46,75)-bh,wMax,bh);
    }
    enum Decision { KEEP, APPLY, RESTORE }
    static Decision choose(State state,boolean fresh,long heap){
        if(heap<=0)return Decision.KEEP;
        if(heap>(3584L<<20))return state.automatic()&&state.original()!=null?Decision.RESTORE:Decision.KEEP;
        if(state.original()!=null||state.hidden()||(!fresh&&!state.automatic()))return Decision.KEEP;
        return Decision.APPLY;
    }
    static State read(Path file)throws IOException{
        if(Files.notExists(file,LinkOption.NOFOLLOW_LINKS))return new State(false,null);
        if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||Files.size(file)>128)throw new IOException();
        return State.decode(Files.readString(file,StandardCharsets.US_ASCII).strip());
    }
    static void write(Path file,State before,State after)throws IOException{
        if(!read(file).equals(before))throw new IOException("Preference changed");
        var tmp=Files.createTempFile(file.getParent(),"mobile-lite-",".tmp");
        Files.writeString(tmp,after.encode()+"\n",StandardCharsets.US_ASCII);
        Files.move(tmp,file,StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);
    }
    static void verifySaved(Path options,Values expected)throws IOException{
        if(!Files.isRegularFile(options,LinkOption.NOFOLLOW_LINKS)||Files.size(options)>1024*1024)
            throw new IOException("No saved preferences");
        var lines=Files.readAllLines(options,StandardCharsets.UTF_8);
        var values=Map.of("renderDistance",expected.view(),"maxFps",expected.rate(),
            "biomeBlendRadius",expected.blend(),"particles",expected.particles());
        for(var kv:values.entrySet())if(!lines.contains(kv.getKey()+":"+kv.getValue()))
            throw new IOException("Video setting not persisted");
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/mobile-lite
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/mobile-lite/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
