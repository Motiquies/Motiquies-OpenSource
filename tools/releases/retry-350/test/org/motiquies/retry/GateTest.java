package org.motiquies.retry;

import java.io.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.*;
import static org.motiquies.retry.Evidence.*;
import static java.nio.file.StandardOpenOption.*;

public final class GateTest {
    private static final Instant T=Instant.parse("2026-01-05T00:00:00Z");
    private static int count,tests;
    private static Path base;
    private static final String MENU="mods/motiquies-menus-0.2.11.jar";
    private static final String NEXT="183c5416dbd52eeb0e300bb151f1219873e2d7101b1f4ef6222b6ba280fb03f4";
    private static final String OLD="3.4.3";
    private static void ok(boolean value) { tests++; if(!value) throw new AssertionError("check "+tests); }
    private static void put(Path p,String data) throws Exception {
        Files.createDirectories(p.getParent());
        Files.writeString(p,data);
    }
    private static String sha(String text) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(text.getBytes(java.nio.charset.StandardCharsets.UTF_8)));
    }
    static final class Case {
        final Path root,dir;
        final RetryGate gate;
        Case(String version) throws Exception {
            root=Files.createDirectory(base.resolve("sample-"+(++count)));
            dir=Files.createDirectory(root.resolve(".motiquies-update"));
            gate=new RetryGate(root,T);
            put(root.resolve("config/motiquies-auto-update.txt"),"on\n");
            put(root.resolve("mods/motiquies-updater.jar"),"placeholder");
            put(root.resolve("options.txt"),"custom");
            put(root.resolve(MENU),"old");
            put(root.resolve("saves/demo/level.dat"),"keep");
            put(root.resolve("mods/custom.jar"),"keep");
            set("current",version+"\n");
        }
        void set(String key,String data)throws Exception { put(dir.resolve(key),data); }
        void fail(String stage,String reason,String version,String target) throws Exception {
            set("failure.txt",T+" "+stage+" "+reason+" "+version+" "+target+" IOException\n");
        }
        void pending(boolean ack) throws Exception {
            set("pending",BRIDGE+"\n"); set("committed","");
            if(ack)set("healthy",BRIDGE+"\n");
        }
        void rollback() throws Exception {
            set("hold","");
            set("events.log",T+" received 10\n"+T.plusSeconds(1)+" MQ1 applied\n"+T.plusSeconds(55)+" restored\n");
            set("journal.tsv",MENU+"\t"+sha("old")+"\t"+NEXT+"\n");
            set("stage/"+MENU,"unused payload");
        }
        void safe() throws Exception {
            ok(Files.readString(root.resolve("saves/demo/level.dat")).equals("keep"));
            ok(Files.readString(root.resolve("mods/custom.jar")).equals("keep"));
            ok(Files.readString(root.resolve("options.txt")).equals("custom"));
        }
        boolean held(){return Files.exists(dir.resolve("hold"));}
        RetryGate.Status inspect() throws Exception {return gate.observe(null);}
        void refused(RetryGate.Status status,String code) throws Exception {
            try {gate.retry(status);throw new AssertionError("expected "+code);}
            catch(RetryGate.Refused blocked){ok(code.equals(blocked.reason));}
            safe();
        }
    }
    private static void helperAfterRollback() throws Exception {
        String name = "mods/motiquies-update-recovery-1.0.0.jar";
        for (String test : List.of("exact","missing-stage","wrong-stage","wrong-file","other-jar",
                                   "newer-copy","not-added","other-target","base-change","backup")) {
            var s = new Case(RELEASE);
            s.rollback();
            String file = test.equals("other-jar") ? "mods/another.jar" : name;
            s.set("failure.txt",T.plusSeconds(54)+" ROLLBACK NO_CONFIRMATION "+RELEASE+" "
                +(test.equals("other-target") ? "3.5.2" : PATCH)+" Rollback\n");
            s.set("journal.tsv",MENU+"\t"+sha("old")+"\t"+NEXT+"\n"+file+"\t"
                +(test.equals("not-added")?sha("previous"):"-")+"\t"+sha("helper")+"\n");
            if (!test.equals("missing-stage")) s.set("stage/"+file,test.equals("wrong-stage")?"edited":"helper");
            if (test.equals("backup")) s.set("backup/"+file,"old");
            put(s.root.resolve(file),test.equals("wrong-file")?"modified":"helper");
            if (test.equals("base-change")) put(s.root.resolve(MENU),"edited");
            var status = s.inspect();
            ok(status != null && status.canRetry() && status.fault().rollback());
            if (test.equals("newer-copy")) put(s.root.resolve(file),"edited");
            if (test.equals("exact")) {
                s.gate.retry(status);
                ok(!s.held() && Files.readString(s.root.resolve(file)).equals("helper"));
            } else {
                s.refused(status, test.equals("backup") ? "BACKUP" : "CHANGED");
                ok(s.held());
            }
            s.safe();
        }
    }
    private static void rollback() throws Exception {
        var s=new Case(OLD);
        s.rollback();
        var status=s.inspect();
        ok(status.canRetry() && status.fault().rollback() && status.fault().target().equals(BRIDGE));
        ok(status.equals(s.inspect()) && s.held());
        try(var f=FileChannel.open(s.dir.resolve("lock"),WRITE); var lock=f.lock()) {
            s.refused(status,"BUSY");
            ok(s.held());
        }
        put(s.root.resolve("config/motiquies-auto-update.txt"),"off\n");
        ok(!enabled(s.root));
        s.refused(status,"DISABLED");
        put(s.root.resolve("config/motiquies-auto-update.txt"),"on\n");
        put(s.root.resolve(MENU),"changed");
        s.refused(status,"CHANGED");
        put(s.root.resolve(MENU),"old");
        s.set("backup/"+MENU,"backup");
        s.refused(status,"BACKUP");
        Files.delete(s.dir.resolve("backup/"+MENU));
        ok(s.held());
        s.gate.retry(status);
        ok(!s.held() && s.inspect()==null);
        s.refused(status,"CHANGED");
        ok(Files.exists(s.dir.resolve("stage/"+MENU)) && Files.exists(s.dir.resolve("journal.tsv")));
        ok(Files.readString(s.root.resolve(MENU)).equals("old"));
        ok(Files.readString(s.dir.resolve("current")).strip().equals(OLD));
        s.rollback(); s.set("healthy","3.4.4\n");
        s.refused(status,"CHANGED");
        ok(s.held());
        var fresh=s.inspect(); ok(fresh.canRetry());
        s.gate.retry(fresh);
        ok(!s.held() && !Files.exists(s.dir.resolve("healthy")));
        s.safe();
    }
    private static void normal() throws Exception {
        for (String v:List.of(OLD,"3.4.4",BRIDGE,RELEASE,"4.0.0")) {
            var s=new Case(v); ok(s.inspect()==null && !s.held());
            s.set("events.log",T+" feed IOException\n"); ok(s.inspect()==null);
            s.set("hold",""); ok(s.inspect()==null && s.held());
        }
        var s=new Case(OLD);
        s.pending(false); ok(s.inspect()==null);
        s.fail("INDEX","ERROR",OLD,"?");
        ok(s.inspect()==null && !s.held());
        s.pending(true); ok(s.inspect()==null);
        s.set("events.log",T+" MQ1 applied\n"+T.plusSeconds(1)+" verified prefetch 3.4.5 -> 3.5.0\n");
        s.fail("DOWNLOAD","TIMEOUT",BRIDGE,RELEASE);
        ok(s.inspect()==null && !s.held());
        var completed=new Case(RELEASE);
        completed.set("events.log",T.plusSeconds(1)+" confirmed 3.5.0\n");
        completed.fail("DOWNLOAD","DNS",BRIDGE,RELEASE);
        ok(completed.inspect()==null && !completed.held());
        completed.fail("DOWNLOAD","DNS",RELEASE,"?");
        ok(completed.inspect()==null);
        var n=new Case(RELEASE);
        n.set("failure.txt","missing or malformed"); ok(n.inspect()==null && !n.held());
        for(String v:List.of("PAUSED","BUSY","READY","CHECK","DOWNLOADING","NOT_YET","foo")) {
            n.fail("DOWNLOAD",v,RELEASE,"?");
            ok(n.inspect()==null);
        }
        var s2=new Case(OLD); s2.pending(false);
        s2.fail("RECOVERY","ERROR","?","?");
        ok(!s2.inspect().canRetry() && !s2.held());
    }
    private static void faults() throws Exception {
        for (String k:List.of("DNS","TLS","SIGNATURE","HTTP_503","TIMEOUT","DIGEST","EXPIRED","STORAGE",
                              "LOCAL_CONFLICT","CHANNEL","ENGINE_DIGEST","ACCESS","ERROR")) {
            var s=new Case(RELEASE);
            s.fail("INDEX",k,RELEASE,"?");
            var issue=s.inspect();
            ok(issue.canRetry() && k.equals(issue.fault().code()) && s.held());
            ok(issue.equals(new RetryGate(s.root,T.plusSeconds(600)).observe(null)));
            s.gate.retry(issue);
            ok(!s.held() && s.inspect()==null && !Files.exists(s.dir.resolve("failure.txt")));
            s.safe();
        }
        var legacy=new Case(OLD);
        legacy.set("events.log",T+" feed IOException\n"+T+" feed SocketTimeoutException\n");
        ok(new RetryGate(legacy.root,T.plusSeconds(3)).observe(null)==null);
        var bad=legacy.inspect();
        ok(bad.canRetry() && bad.fault().code().equals("ROUTES") && legacy.held());
        legacy.gate.retry(bad);
        ok(!legacy.held() && new RetryGate(legacy.root,T.plusSeconds(3)).observe(null)==null);
        var previous=new Case(OLD); previous.pending(true);
        var live=previous.gate.observe(new Fault(T,"DOWNLOAD","TIMEOUT",BRIDGE,RELEASE));
        ok(live.canRetry() && previous.held() && live.equals(previous.inspect()));
        previous.gate.retry(live);
        ok(!previous.held() && Files.exists(previous.dir.resolve("committed"))
                && versionAt(previous.dir.resolve("healthy")).equals(BRIDGE)
                && versionAt(previous.dir.resolve("pending")).equals(BRIDGE));
        var deferred=new Case(OLD); deferred.pending(true);
        deferred.fail("DOWNLOAD","CONNECT",BRIDGE,RELEASE);
        var stale=deferred.inspect();ok(stale.canRetry() && deferred.held());
        deferred.set("current",BRIDGE);Files.delete(deferred.dir.resolve("pending"));
        deferred.set("events.log",T.plusSeconds(30)+" confirmed 3.4.5\n");
        deferred.refused(stale,"CHANGED");
        var active=deferred.inspect();
        ok(active.canRetry() && deferred.held());
        deferred.gate.retry(active); ok(!deferred.held());
        var wrong=new Case(BRIDGE);
        wrong.fail("LOCAL","LOCAL_CONFLICT",BRIDGE,RELEASE);
        var view=wrong.inspect();
        wrong.set("pending",RELEASE);wrong.set("committed","");
        wrong.refused(view,"CHANGED");
        ok(wrong.held());
    }
    private static void guards() throws Exception {
        for (String name:List.of("../mods/abc.jar","mods/foo/../../x","C:/bad","mods/./x",
                "mods/a\\b","mods/motiquies-updater.jar","saves/demo/level.dat","mods/","mods/.","mods/a:stream")) {
            var s=new Case(OLD); s.rollback();
            s.set("journal.tsv",name+"\t-\t"+NEXT+"\n");
            s.refused(s.inspect(),"JOURNAL"); ok(s.held());
        }
        var s=new Case(OLD);s.rollback();
        s.set("hold","manual"); ok(!s.inspect().canRetry());
        var missing=new Case(OLD);missing.rollback();
        Files.delete(missing.root.resolve("mods/motiquies-updater.jar"));
        missing.refused(missing.inspect(),"UPDATER");
        var corrupt=new Case(OLD);corrupt.rollback();corrupt.set("journal.tsv","bad metadata");
        corrupt.refused(corrupt.inspect(),"JOURNAL");
        var tamper=new Case(OLD);tamper.rollback();var ticket=tamper.inspect();
        tamper.set("failure.txt",T+" LOCAL ERROR 3.4.3 3.4.5 IOException\n");
        tamper.refused(ticket,"CHANGED");ok(tamper.held());
        var other=new Case(OLD); other.rollback();
        try {
            var alias=other.dir.resolve("backup");
            Files.createSymbolicLink(alias,other.root.resolve("saves"));
            other.refused(other.inspect(),"LINK");
            ok(other.held());
        } catch (FileSystemException|UnsupportedOperationException ex) {
            System.out.println("No filesystem symlink privilege. Link fixture skipped.");
        }
    }
    private static void logs() throws Exception {
        var s=new Case(OLD);s.pending(false);
        var a=new Checkpoints(s.dir);
        a.note("TITLE");
        a.note("TITLE_LEFT","after=12");
        a.note("TITLE","<untrusted>");
        ok("TITLE_LEFT".equals(Checkpoints.readPrior(s.dir)));
        var b=new Checkpoints(s.dir);
        ok(b.anotherInstance());
        b.end();
        a.note("NO_RECEIPT");
        a.note("CLOSE");
        a.end();
        ok("NO_RECEIPT+CLOSE".equals(Checkpoints.readPrior(s.dir)));
        String old=Files.readString(s.dir.resolve("support.log"));
        ok(!old.contains("<untrusted>") && !old.contains(s.root.toString()));
        s.set("support.log","x".repeat(Checkpoints.CAP-5));
        var c=new Checkpoints(s.dir);
        c.note("ACK_WRITTEN");
        c.end();
        ok(Files.size(s.dir.resolve("support.log"))<Checkpoints.CAP);
        ok(Files.size(s.dir.resolve("support.previous.log"))==Checkpoints.CAP-5);
        ok("ACK_WRITTEN+JVM_END".equals(Checkpoints.readPrior(s.dir)));
        var fault=new Fault(Instant.now().plusSeconds(30),"ROLLBACK","NO_CONFIRMATION",OLD,BRIDGE);
        ok(Checkpoints.failedAttempt(s.dir,fault).equals("ACK_WRITTEN+JVM_END"));
        s.set("support.log",old);
        ok(Checkpoints.failedAttempt(s.dir,fault).equals("NO_RECEIPT+CLOSE"));
        s.set("support.log",old.replace("pending="+BRIDGE, "pending=?"));
        ok(Checkpoints.failedAttempt(s.dir,fault).equals("NONE"));
        Checkpoints.bridge("DOWNLOAD 1 20 311 123");
        ok(Checkpoints.signal.get()==null);
        Checkpoints.bridge("ERROR DOWNLOAD DNS");
        ok(Checkpoints.signal.getAndSet(null).stage().equals("DOWNLOAD"));
        Checkpoints.bridge("ERROR ROLLBACK HOLD");
        ok(Checkpoints.signal.get()==null);
        Checkpoints.bridge("READY");ok(!Checkpoints.bridgeActive && Checkpoints.bridgeReady);
        Checkpoints.bridge("PAUSED");ok(!Checkpoints.bridgeReady);
        Checkpoints.bridge("INDEX");ok(Checkpoints.bridgeActive && !Checkpoints.bridgeReady);
        Checkpoints.bridge("ERROR INDEX CONNECT");ok(!Checkpoints.bridgeActive && !Checkpoints.bridgeReady);
        ok(Checkpoints.signal.getAndSet(null).code().equals("CONNECT"));
    }
    public static void main(String[] args)throws Exception {
        base=Files.createDirectory(Path.of(args[0]));
        normal(); rollback(); helperAfterRollback(); faults(); guards(); logs();
        int panels=0;
        for (int width=320;width<=1920;width+=16)for(int height=200;height<=1080;height+=8) {
            Panel p=Panel.fit(width,height);
            if (p.x()<0 || p.y()<0 || p.right()>=width || p.bottom()>=height
                || p.text(0)-6<p.top() || p.text(5)+6>=p.foot() || p.area()<76
                || p.text(1)-p.text(0)<10) throw new AssertionError("geometry "+width+"x"+height);
            for (int w:List.of(98,113)) {
                int[] title=Panel.anchor(width,height,w,true);
                int[] opts=Panel.anchor(width,height,w,false);
                if (title[0]<60 || title[0]+w>width-134 || title[1]+18>25
                        || opts[0]+w>=width-6 || opts[1]<51 || opts[1]+18>Math.min(83,height-100))
                    throw new AssertionError("shortcut "+width);
            }
            panels++;
        }
        System.out.println("Recovery checks passed. Fixtures "+count+", assertions "+tests+", panel sizes "+panels);
    }
}
