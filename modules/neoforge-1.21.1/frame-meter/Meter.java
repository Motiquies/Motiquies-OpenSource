package moe.motiquies.meter;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.*;
import net.minecraft.network.chat.Component;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.ModList;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.neoforge.client.event.*;
import net.neoforged.neoforge.client.ClientCommandHandler;
import net.neoforged.neoforge.common.NeoForge;

@Mod(value="motiquies_meter",dist=Dist.CLIENT)
public final class Meter {
    static final Minecraft game(){return Minecraft.getInstance();}
    static String tr(String zh,String en){return game().options.languageCode.startsWith("zh")?zh:en;}
    static void notifyPlayer(String s){
        if(game().player!=null)game().player.displayClientMessage(Component.literal(s),false);
    }
    private static Meter active;
    private static volatile boolean writing;
    private static long sparkUntil;
    private long[][] rows;
    private final long[] start=new long[Report.PHASES.length],cost=new long[start.length];
    private int n,slot;
    private float yaw,pitch;
    private long prev,warm,elapsed,origin,started;
    private String settings;
    private Thread owner;
    private boolean joint;
    private Set<Path> previous;
    private Timing timing;
    private static final org.slf4j.Logger log=org.slf4j.LoggerFactory.getLogger("MotiquiesDiagnostics");
    private static long lastLog;
    private static int lastScene=-1;
    private static void snapshot(){
        var m=game();
        int scene=m.level==null?0:(m.screen==null?1:2);
        long t=System.nanoTime();
        if(lastLog!=0 && t-lastLog<(scene==lastScene?30L:5L)*1_000_000_000L)return;
        lastLog=t;lastScene=scene;
        var r=Runtime.getRuntime();
        var w=m.getWindow();
        log.info("scene={} screen={} fps={} size={}x{} render={} sim={} heapMiB={}/{} entities={} capture={}",
            scene==0?"menu":"world",m.screen==null?"game":m.screen.getClass().getSimpleName(),
            m.getFps(),w.getWidth(),w.getHeight(),m.options.renderDistance().get(),m.options.simulationDistance().get(),
            (r.totalMemory()-r.freeMemory())/1048576,r.maxMemory()/1048576,m.level==null?0:m.level.getEntityCount(),active!=null);
        if(active!=null && active.n>0){
            long[][] data=active.rows;int i=active.n-1;
            for(int j=0;j<16 && i>0 && data[Report.GPU][i]<0;j++)i--;
            log.info("last sample ns frame={} tick={} world={} swap={} thread_cpu={} gpu_span={}",
                data[0][i],data[1][i],data[2][i],data[6][i],data[Report.CPU][i],data[Report.GPU][i]);
        }
    }
    public static void render(boolean enter){
        Meter a=active;
        if(a!=null && Thread.currentThread()==a.owner)a.timing.render(enter);
    }

    public Meter(){
        log.info("Client diagnostics online, Java {}, architecture {}, heap limit {} MiB",Runtime.version(),System.getProperty("os.arch"),Runtime.getRuntime().maxMemory()/1048576);
        NeoForge.EVENT_BUS.addListener(this::menu);
        NeoForge.EVENT_BUS.addListener(this::leave);
    }
    private void leave(ClientPlayerNetworkEvent.LoggingOut e){if(active!=null)active.stop(false);}
    private void menu(ScreenEvent.Init.Post e){
        if(!(e.getScreen() instanceof PauseScreen p)||!p.showsPauseMenu())return;
        e.addListener(Button.builder(Component.literal(active==null?tr("性能诊断","Diagnostics"):tr("结束并保存","Stop and save")),b->{
            if(active==null)game().setScreen(new Panel(p));
            else {active.stop(true);game().setScreen(null);}
        }).bounds(4,6,113,20).build());
    }
    private final class Panel extends Screen {
        private final Screen parent;
        Panel(Screen p){super(Component.literal(tr("性能诊断","Diagnostics")));parent=p;}
        @Override public void onClose(){game().setScreen(parent);}
        @Override protected void init(){
            int x=width/2-125,y=height/2;
            addRenderableWidget(Button.builder(Component.literal(tr("仅记录慢帧 · 60 秒","Frames only · 60 s")),b->begin(false)).bounds(x,y-21,250,20).build()).active=!writing;
            addRenderableWidget(Button.builder(Component.literal(tr("联合记录 · CPU / GPU + spark","CPU / GPU + spark (recommended)")),b->begin(true)).bounds(x,y-47,250,20).build()).active=!writing&&ModList.get().isLoaded("spark")&&(sparkUntil==0||System.nanoTime()-sparkUntil>=0);
            addRenderableWidget(Button.builder(Component.literal(tr("返回","Back")),b->onClose()).bounds(x,y+71,250,20).build());
        }
        @Override public void render(GuiGraphics g,int mx,int my,float pt){
            super.render(g,mx,my,pt);
            int x=width/2,y=height/2;
            g.drawCenteredString(font,title,x,y-82,0xffffff);
            String[] lines={tr("预热 3 秒，按平时习惯操作。","3 s warmup. Play as usual."),
                tr("60 秒慢帧、活动、内存与 CPU / GPU。","60 s of frame, CPU, GPU & memory data."),
                tr("保存在实例目录 motiquies-bench/","Saved to motiquies-bench/"),
                tr("联合模式满 70 秒时收尾，跳过失焦帧。","Joint mode ends after 70 s. Focused frames only."),
                tr("仅本机 config/spark/，分享前检查隐私。","Local config/spark/. Check before sharing.")};
            for(int i=0;i<lines.length;i++)g.drawCenteredString(font,lines[i],x,y+(i==0?-63:3+i*14),0xffffff);
        }
    }
    private void begin(boolean spark){
        if(active!=null||writing||game().player==null)return;
        var m=game(); var w=m.getWindow();
        settings=w.getWidth()+"x"+w.getHeight()+" render="+m.options.renderDistance().get()+" sim="+m.options.simulationDistance().get()+" vsync="+m.options.enableVsync().get()+" fpsLimit="+m.options.framerateLimit().get()+" heapMiB="+Runtime.getRuntime().maxMemory()/1048576;
        settings+="\n"+Report.settings(m.gameDirectory.toPath());
        settings+="\njava="+Runtime.version()+" arch="+System.getProperty("os.arch")+" cores="+Runtime.getRuntime().availableProcessors();
        for(String id:List.of("neoforge","minecraft","create","sodium","iris","distanthorizons","xaerominimap","xaeroworldmap","mapsyncer","spark","motiquies_frame_pacing","motiquies_meter"))
            settings+=" "+id+"="+ModList.get().getModContainerById(id).map(x->x.getModInfo().getVersion().toString()).orElse("absent");
        try {
            Class<?> iris=Class.forName("net.irisshaders.iris.api.v0.IrisApi");
            settings+=" shaders="+iris.getMethod("isShaderPackInUse").invoke(iris.getMethod("getInstance").invoke(null));
        }catch(ReflectiveOperationException|RuntimeException|LinkageError ignored){settings+=" shaders=unknown";}
        n=0;elapsed=prev=warm=origin=0;started=System.currentTimeMillis();
        timing=new Timing();settings+="\ngpu="+timing.device;
        rows=new long[Report.COLUMNS.length][32768];Arrays.fill(rows[Report.GPU],-1L);
        owner=Thread.currentThread();
        Arrays.fill(start,0);Arrays.fill(cost,0);
        joint=false;previous=null;
        if(spark&&ModList.get().isLoaded("spark")&&(sparkUntil==0||System.nanoTime()-sparkUntil>=0)){
            // Only the local NeoForge dispatcher. Never send a command to the server.
            try{
                try{previous=Bundle.list(m.gameDirectory.toPath());}catch(java.io.IOException ignored){}
                joint=ClientCommandHandler.runCommand("sparkc profiler start --timeout 70 --save-to-file");
                if(joint)sparkUntil=System.nanoTime()+70_000_000_000L;
            }catch(RuntimeException unavailable){joint=false;}
        }
        active=this;m.setScreen(null);
        notifyPlayer(spark&&!joint?tr("spark 未启动，继续记录慢帧。","spark unavailable. Recording frames only."):
            tr("预热 3 秒，照常操作。结果仅保存至本机。","3 s warmup. Play normally. Results stay local."));
    }
    public static void mark(int i,boolean enter){
        Meter a=active;
        if(a==null||Thread.currentThread()!=a.owner)return;
        if(enter)a.start[i]=System.nanoTime();
        else if(a.start[i]!=0){a.cost[i]+=System.nanoTime()-a.start[i];a.start[i]=0;}
    }
    public static void frame(){
        snapshot();
        Meter a=active;
        if(a==null||Thread.currentThread()!=a.owner)return;
        a.take();
    }
    private void take(){
        var m=game();var p=m.player; long cpu=timing.cpuDelta();int recorded=-1;boolean done=false;
        if(m.screen!=null||m.getOverlay()!=null||m.level==null||p==null||!m.isWindowActive()||m.isPaused())prev=0;
        else {
            long now=System.nanoTime();
            if(prev!=0){
                long dt=now-prev;
                if(warm<3_000_000_000L)warm+=dt;
                else {
                    if(n==0)origin=prev;
                    recorded=n;rows[Report.CPU][n]=cpu;rows[0][n]=dt;
                    for(int k=1;k<start.length;k++)rows[k][n]=cost[k];
                    int k=start.length;
                    rows[k++][n]=System.currentTimeMillis();
                    rows[k++][n]=(now-origin)/1000;
                    rows[k++][n]=p.getDeltaMovement().horizontalDistanceSqr()>0.0001?1:0;
                    rows[k++][n]=(Math.abs(p.getYRot()-yaw)+Math.abs(p.getXRot()-pitch)>0.1)?1:0;
                    rows[k++][n]=slot!=p.getInventory().selected?1:0;
                    rows[k++][n]=p.swinging?1:0;
                    rows[k++][n]=m.level.getEntityCount();
                    var rt=Runtime.getRuntime();
                    rows[k][n]=(rt.totalMemory()-rt.freeMemory())/1048576;
                    elapsed+=dt;
                    if(++n==rows[0].length||elapsed>=60_000_000_000L)done=true;
                }
            }
            prev=now;slot=p.getInventory().selected;yaw=p.getYRot();pitch=p.getXRot();
        }
        timing.resolve(rows[Report.GPU],recorded);
        Arrays.fill(start,0);Arrays.fill(cost,0);
        if(done || (joint && System.currentTimeMillis()-started>=70_000L))stop(true);
    }
    private void stop(boolean inform){
        active=null;timing.close();var m=game();var table=rows;int count=n;rows=null;
        if(count==0){if(inform)notifyPlayer(tr("没有有效帧，请等待预热结束。","No frames. Wait for warmup."));return;}
        Path dir=m.gameDirectory.toPath().resolve("motiquies-bench");
        String cfg=settings+"\nstart_epoch_ms="+started+" spark_local_requested="+joint;
        String label=tr("已保存至 ","Saved to ");
        long startId=started;boolean bundle=joint;Set<Path> prior=previous;
        writing=true;
        CompletableFuture.supplyAsync(()->Report.save(dir,table,count,cfg,startId)).whenComplete((msg,error)->{
            writing=false;
            if(error==null&&bundle)Bundle.schedule(dir.getParent(),startId,prior,result->{
                log.info("Local diagnostic bundle {}",result);
                if(inform)m.execute(()->notifyPlayer(result.equals("separate")?tr("报告已分开保存，请核对 spark 提示。","Check spark output separately."):tr("联合报告已生成，请先检查隐私。","Review before sharing. ")+ "motiquies-bench/"+result));
            });
            if(inform)m.execute(()->notifyPlayer(error==null?label+"motiquies-bench/ "+msg:tr("保存失败，请检查空间与权限。","Save failed. Check disk space.")));
        });
    }
}


/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-meter
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-meter/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
