package org.motiquies.menus;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.TimeUnit;
public final class MenuTest {
    public static void main(String[] args) throws Exception {
        qa.Isolated.setup(args[1],args[2]);
        Path root=Path.of(args[0]).toRealPath();
        if(!Files.isRegularFile(root.resolve("qa-only")))throw new IllegalArgumentException("not QA");
        var data=new HashMap<String,String>();
        for(String line:Files.readAllLines(Path.of(args[3]))){var row=line.split("\t");data.put(row[0],row[1]);}
        if (args[2].equals("badcore"))data.remove("motiquies_menus");
        System.out.println("core="+UpdateConfirmation.confirm(root.resolve(".motiquies-update"),data::get));
        if(args[4].equals("end"))return;
        if(args[4].equals("direct") && System.getProperty("os.name").startsWith("Windows")) {
            // Exercise the POSIX path on the Windows test filesystem. Real Android is a separate pass.
            System.setProperty("os.name","Linux");
        }
        for (int pass=0;pass<=(args[2].equals("retry")?1:0);pass++) {
            if(args[2].equals("retry")) qa.Isolated.change(pass==0?"stopdoll":"ok");
            if(!BridgeProgress.start(root))throw new AssertionError("not started");
            long end = System.nanoTime()+TimeUnit.SECONDS.toNanos(195);
            var seen=new HashSet<String>();
            boolean done = false;
            while (System.nanoTime()<end) {
                var v=BridgeProgress.view;
                if(v.ready() || v.error() || v.paused()) {
                    System.out.println("result="+v.diagnostic()+" "+v.percent()+"%");
                    done=true;break;
                }
                if (v.percent()<0 || v.percent()>=100)throw new AssertionError();
                if (v.total()>0 && (v.index()<1 || v.index()>v.count() || v.done()>v.total()))throw new AssertionError(v);
                String key=v.stage()+(v.index()>0?"-"+v.index():"");
                if(seen.add(key))System.out.println(key+" "+v.percent()+"%");
                Thread.sleep(4);
            }
            if(!done)throw new IllegalStateException("timeout");
            System.out.println("states="+seen.size());
            for(Thread t:Thread.getAllStackTraces().keySet())if(t.getName().equals("Motiquies bridge prefetch"))t.join(5000);
        }
    }
}
