package org.motiquies.retry;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.*;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.options.OptionsScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.*;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.GameShuttingDownEvent;
import static org.motiquies.retry.Evidence.*;

@Mod(value="motiquies_retry", dist=Dist.CLIENT)
public final class RetryClient {
    private static final String UPDATE="org.motiquies.menus.UpdateScreen";
    private final Path root=FMLPaths.GAMEDIR.get();
    private final Checkpoints trace;
    private RetryGate gate;
    private volatile RetryGate.Status issue;
    private volatile boolean busy,armed;
    private volatile String refused="";
    private int frames, interruptions, attempts;
    private boolean acknowledged,firstFrame,shown,guiConfirmed,seenMenu;
    private boolean enabled;
    private Fault deferred;
    private long nextProbe;
    private final Set<Button> shortcuts=Collections.newSetFromMap(new WeakHashMap<>());
    private Button toggle;
    private BridgeButtons bridgeButtons;
    private Component toggleText;
    private String core="NOT_CHECKED", priorAttempt="NONE";

    public RetryClient(IEventBus modBus) {
        Checkpoints.early(root);
        trace=Checkpoints.get();
        if (!ModList.get().isLoaded("motiquies_menus")) return;
        log("MOD","");
        try {
            gate=new RetryGate(root,Checkpoints.processStart());
            enabled=Evidence.enabled(root);
            observe(null);
        } catch (IOException|RuntimeException e) { log("UNREADABLE","phase=START"); }
        modBus.addListener(this::setup);
        var bus=NeoForge.EVENT_BUS;
        bus.addListener(EventPriority.LOWEST,this::init);
        bus.addListener(EventPriority.LOWEST,this::opening);
        bus.addListener(EventPriority.LOWEST,this::frame);
        bus.addListener(this::close);
    }

    private void log(String stage,String extra) { if (trace!=null) trace.note(stage,extra); }
    private void setup(FMLClientSetupEvent event) { log("SETUP",""); }
    private void close(GameShuttingDownEvent event) { log("CLOSE","title_frames="+frames); }

    private void observe(Fault bridge) {
        if (gate==null || armed || busy) return;
        try {
            var result=gate.observe(bridge);
            deferred=null;
            attempts=0;
            if (result!=null && !result.equals(issue)) {
                log(result.fault().rollback()?"ROLLBACK":"ISSUE",result.fault().tag());
                priorAttempt=trace==null?"NONE":trace.failedAttempt(result.fault());
                shown=false;
            }
            issue=result;
        } catch (IOException|RuntimeException e) {
            if (e instanceof RetryGate.Refused r && r.reason.equals("BUSY") && ++attempts<=30) {
                deferred=bridge;
                nextProbe=System.nanoTime()+250_000_000L;
            } else {
                nextProbe=0;
                log("UNREADABLE","phase=INSPECT");
            }
        }
    }

    private void verifyCore(String target) {
        if (!Set.of(BRIDGE,RELEASE,PATCH).contains(target)) return;
        try (var in=RetryClient.class.getResourceAsStream("/verification/"+target+".tsv")) {
            if (in==null) return;
            List<String> different=new ArrayList<>();
            int checked=0;
            for (String row : new String(in.readAllBytes(),StandardCharsets.UTF_8).lines().toList()) {
                if (row.isBlank()) continue;
                String[] r=row.split("\t",-1);
                if (r.length!=2 || !r[0].matches("[a-z0-9_]{1,55}")) return;
                var actual=ModList.get().getModContainerById(r[0]).map(c -> c.getModInfo().getVersion().toString());
                if (!r[1].equals(actual.orElse(""))) different.add(r[0]);
                checked++;
            }
            if (checked!=(target.equals(BRIDGE)?13:target.equals(PATCH)?27:25)) return;
            core=(checked-different.size())+"/"+checked;
            log(different.isEmpty()?"CORE_OK":"CORE_DIFF","matched="+core
                +(different.isEmpty()?"":" ids="+String.join(",",different.subList(0,Math.min(2,different.size())))));
        } catch (IOException|RuntimeException ex) { log("UNREADABLE","phase=CORE"); }
    }

    /** Mirror the real eligibility check. Never create or accept a healthy receipt here. */
    private void startup(Minecraft mc) {
        if (guiConfirmed || trace==null) return;
        if (!firstFrame) {
            firstFrame=true;
            log("CLIENT","");
            verifyCore(trace.pending());
        }
        if (!(mc.screen instanceof TitleScreen) || mc.getOverlay()!=null || !mc.isGameLoadFinished()) {
            if (frames>0 && frames<45) {
                if (++interruptions<=3) log("TITLE_LEFT","after="+frames);
                frames=0;
            }
            return;
        }
        frames++;
        if (frames==1 && interruptions<3) log("TITLE","");
        if (frames<45) return;
        if (frames==45) log("TITLE_45","");
        if (UNKNOWN.equals(trace.pending())) { guiConfirmed=true; return; }
        if (frames==45 || frames==47 || frames==60) {
            try {
                Path d=root.resolve(".motiquies-update");
                if (!Files.isDirectory(d,LinkOption.NOFOLLOW_LINKS)) {guiConfirmed=true;return;}
                String ack=versionAt(d.resolve("healthy"));
                if (trace.pending().equals(ack)) {
                    acknowledged=true;
                    guiConfirmed=true;
                    log("ACK_WRITTEN","matched="+core);
                } else if (frames==60) {
                    guiConfirmed=true;
                    log(UNKNOWN.equals(ack)?"NO_RECEIPT":"ACK_OTHER","matched="+core);
                }
                if (frames==45 && !Files.isRegularFile(d.resolve("committed"),LinkOption.NOFOLLOW_LINKS))
                    log("NO_COMMIT","");
            } catch (IOException|RuntimeException e) { log("UNREADABLE","phase=ACK"); guiConfirmed=true; }
        }
    }
    private static boolean manual(Screen screen) { return screen!=null && screen.getClass().getName().equals(UPDATE); }
    static boolean chinese() { return Minecraft.getInstance().getLanguageManager().getSelected().startsWith("zh"); }
    static String tr(String zh,String en) { return chinese()?zh:en; }
    static String retryLabel() { return tr("重新尝试自动更新","Retry auto-update"); }
    private boolean visible() {
        return issue!=null && enabled && !armed && !busy && !Checkpoints.bridgeActive;
    }
    private void syncEnabled() {
        enabled=Evidence.enabled(root);
        boolean show=visible() && issue.canRetry();
        for (var entry:shortcuts) entry.active=entry.visible=show;
    }
    private void frame(RenderFrameEvent.Post event) {
        if (gate==null || armed) return;
        Minecraft mc=Minecraft.getInstance();
        if (!guiConfirmed) startup(mc);
        if (busy || mc.level!=null) return;
        Fault signal=Checkpoints.signal.getAndSet(null);
        if (signal!=null) {
            nextProbe=0; attempts=0;
            observe(signal);
            syncEnabled();
        } else if (nextProbe!=0 && System.nanoTime()>=nextProbe) {
            nextProbe=0;
            observe(deferred);
            syncEnabled();
        }
        if (bridgeButtons!=null) {
            if (mc.screen!=bridgeButtons.screen) bridgeButtons=null;
            else bridgeButtons.update();
        }
        if (issue==null) return;
        if (mc.screen instanceof OptionsScreen && toggle==null) {
            for (var item:mc.screen.children()) {
                if (item instanceof Button btn && btn.getMessage().getContents() instanceof TranslatableContents text
                      && (text.getKey().endsWith(".auto_on") || text.getKey().endsWith(".auto_off"))) {
                    toggle=btn; break;
                }
            }
        }
        if (mc.screen instanceof OptionsScreen && toggle!=null && toggle.getMessage()!=toggleText) {
            toggleText=toggle.getMessage();
            syncEnabled();
        }
        if (shown || !visible() || mc.getOverlay()!=null || !mc.isGameLoadFinished()) return;
        // Never replace an unconfirmed title during its 45-frame health window.
        Screen here=mc.screen;
        if (!(here instanceof TitleScreen || manual(here))) return;
        if (trace!=null && !UNKNOWN.equals(trace.pending()) && !acknowledged && !guiConfirmed) return;
        if (here instanceof TitleScreen && !guiConfirmed) return;
        shown=true;
        mc.tell(()->{
            if (mc.screen==here && visible()) {
                Screen parent=manual(here)?new TitleScreen():here;
                mc.setScreen(page(parent,RecoveryScreen.Page.STATUS));
            } else if (mc.screen instanceof TitleScreen || manual(mc.screen)) shown=false;
        });
    }
    private RecoveryScreen page(Screen parent,RecoveryScreen.Page page) {
        shown=true;
        log("PRESENT",page.name());
        return new RecoveryScreen(this,parent,page);
    }

    private void opening(ScreenEvent.Opening event) {
        Screen next=event.getNewScreen();
        if (issue==null || busy || armed) return;
        if (next instanceof TitleScreen || next instanceof OptionsScreen) {
            toggle=null; toggleText=null;
            syncEnabled();
        }
        boolean site=next instanceof net.minecraft.client.gui.screens.ConfirmLinkScreen
            && event.getCurrentScreen() instanceof TitleScreen
            && next.getNarrationMessage().getString().strip().endsWith(RecoveryScreen.URL);
        if (!manual(next) && !site) return;
        syncEnabled();
        if (!visible()) return;
        Screen current=event.getCurrentScreen();
        boolean auto=!site && !shown && !seenMenu;
        Screen parent=current==null || manual(current) || current instanceof RecoveryScreen?new TitleScreen():current;
        event.setNewScreen(page(parent,auto?RecoveryScreen.Page.STATUS:RecoveryScreen.Page.MANUAL));
        seenMenu=true;
    }

    private void init(ScreenEvent.Init.Post event) {
        Screen screen=event.getScreen();
        AddressLabel.apply(event);
        bridgeButtons=manual(screen)?BridgeButtons.find(screen):null;
        if (bridgeButtons!=null) bridgeButtons.update();
        toggle=null; toggleText=null;
        if (Minecraft.getInstance().level!=null || !(screen instanceof OptionsScreen || screen instanceof TitleScreen)
                || armed || (issue==null && !BRIDGE.equals(trace==null?"":trace.pending())
                && !Checkpoints.bridgeActive)) return;
        syncEnabled();
        if (issue!=null && !issue.canRetry()) return;
        String label=retryLabel();
        int width=Math.max(98,Math.min(113,Minecraft.getInstance().font.width(label)+14));
        int height=18;
        // Other LOWEST listeners may still add the theme and update buttons after us.
        // Reserve the brand, the whole right group and the screen heading up front.
        int[] cell=Panel.anchor(screen.width,screen.height,width,screen instanceof TitleScreen);
        Button shortcut=Button.builder(Component.literal(label),b->{
            syncEnabled();
            if (visible()) Minecraft.getInstance().setScreen(page(screen,RecoveryScreen.Page.CONFIRM));
        }).bounds(cell[0],cell[1],width,height).build();
        shortcut.setTooltip(Tooltip.create(Component.literal(tr("上次升级未完成。查看原因并确认重试。",
                                                                "Review the failed update before retrying."))));
        shortcuts.add(shortcut);
        shortcut.active=shortcut.visible=visible();
        event.addListener(shortcut);
    }
    RetryGate.Status issue() { return issue; }
    String reason() { return issue==null?"":!refused.isEmpty()?refused:issue.blocked(); }
    boolean canRetry() { return visible() && issue.canRetry(); }
    boolean busy() { return busy; }
    boolean armed() { return armed; }
    String previous() { return priorAttempt; }

    /** A second click or a concurrent launch cannot retire a new hold with a stale UI token. */
    void request(RecoveryScreen screen) {
        if (!canRetry()) return;
        busy=true;
        refused="";
        log("RESUME","requested=1");
        var shownStatus=issue;
        CompletableFuture.runAsync(()->{
            try {
                if (trace!=null && trace.anotherInstance()) throw new RetryGate.Refused("OVERLAP");
                gate.retry(shownStatus);
                armed=true;
                log("RESUME","scheduled=1");
            } catch (IOException | RuntimeException ex) {
                refused=ex instanceof RetryGate.Refused r?r.reason:
                    ex instanceof AccessDeniedException?"ACCESS":"IO";
                log("REFUSED",refused);
            }
        }).whenComplete((ignored,error)->Minecraft.getInstance().tell(()->{
            if (error!=null) refused="IO";
            busy=false;
            if (armed) issue=null;
            syncEnabled();
            if (Minecraft.getInstance().screen==screen) screen.finished();
        }));
    }
    void exiting() { log("EXIT_REQUEST",""); }
    String report() {
        var issue=this.issue;
        if (issue==null) return "";
        var f=issue.fault();
        return "Motiquies Update Recovery 1.0.0\n"+f.time()+" UTC\n"
            +"current="+issue.current()+" target="+f.target()+" phase="+f.stage()+" reason="+f.code()
            +"\nfailed_attempt="+previous()+" current_core="+core+" overlap="+(trace!=null && trace.anotherInstance()?1:0)
            +" check="+(reason().isEmpty()?"-":reason())+" session="+(trace==null?"-":trace.id())
            +" log="+(trace!=null && trace.available()?"support.log":"unavailable")
            +"\nJava "+Runtime.version().feature()+" / Minecraft 1.21.1";
    }
}
