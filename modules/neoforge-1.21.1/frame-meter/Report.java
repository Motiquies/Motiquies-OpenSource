package moe.motiquies.meter;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;

final class Report {
    static final String[] PHASES={"frame","tick","world","block_draw","hud","poll","swap","block_tick","entities","player","particles","textures","input"};
    static final int CPU=PHASES.length+8, GPU=CPU+1;
    static final String[] COLUMNS=Stream.concat(Arrays.stream(PHASES).map(k->k+"_ns"),
        Stream.of("epoch_ms","end_us","moving","turning","slot_change","swinging","entities_loaded","heap_used_mib","render_thread_cpu_ns","gpu_render_span_ns")).toArray(String[]::new);
    static String settings(Path game){
        var p=new Properties();
        Path path=game.resolve("config/motiquies-performance.properties");
        if(Files.isRegularFile(path))try(var in=Files.newInputStream(path)){p.load(in);}
        catch(IOException|IllegalArgumentException ex){return "tuning=unavailable";}
        StringJoiner result=new StringJoiner(" ");
        for(String k:"dh transforms placement textures ambient map radar map_progress combat roster".split(" "))
            result.add((k.equals("dh")?"dh_shader":k)+"="+Boolean.parseBoolean(p.getProperty(k,k.equals("dh")||k.equals("combat")?"true":"false")));
        try(var lines=Files.lines(game.resolve("config/DistantHorizons.toml"))){
            String mode=lines.map(String::trim).filter(s->s.startsWith("rendererMode =")).findFirst().orElse("");
            result.add("dh_render="+(mode.contains("\"DISABLED\"")?"off":mode.contains("\"DEFAULT\"")?"on":"unknown"));
        }catch(IOException|UncheckedIOException err){result.add("dh_render=unknown");}
        return result.toString();
    }
    private static String fmt(String f,Object... args){return String.format(Locale.ROOT,f,args);}
    static String save(Path folder,long[][] d,int n,String cfg,long start){
        if(n<=0||d.length!=COLUMNS.length)throw new IllegalArgumentException("invalid session");
        Integer[] frames=IntStream.range(0,n).boxed().toArray(Integer[]::new);
        Arrays.sort(frames,Comparator.comparingLong((Integer i)->d[0][i]).reversed());
        int tail=(n+99)/100;
        long total=0,slow=0;int spikes=0;
        boolean[] bad=new boolean[n];
        for(int i=0;i<n;i++){
            total+=d[0][i];if(d[0][i]>33_333_333)spikes++;
            if(i<tail){bad[frames[i]]=true;slow+=d[0][frames[i]];}
        }
        String headline=fmt("FPS %.2f   1%% Low %.2f   P99 %.2f ms",n*1e9/total,tail*1e9/slow,d[0][frames[n/100]]/1e6);
        String id="bench-"+start;
        try{
            Files.createDirectories(folder);
            try(var out=Files.newBufferedWriter(folder.resolve(id+".csv"),StandardOpenOption.CREATE_NEW)){
                out.write(String.join(",",COLUMNS)+",frame_index,slowest_1pct\n");
                StringBuilder line=new StringBuilder(220);
                for(int i=0;i<n;i++){
                    line.setLength(0);
                    for(long[] column:d)line.append(column[i]).append(',');
                    out.write(line.append(i).append(',').append(bad[i]?1:0).append('\n').toString());
                }
            }
            try(var out=Files.newBufferedWriter(folder.resolve(id+".txt"),StandardOpenOption.CREATE_NEW)){
                out.write(headline+"\n"+cfg+"\nframes="+n+" seconds="+total/1e9+" slow_count="+tail+" over_33ms="+spikes+"\n");
                out.write("阶段耗时 / Render thread wall time (ms). 子阶段可能嵌套，不能相加。Nested stages overlap. Swap includes waits. -1 = unavailable. GPU interval includes possible queue starvation.\n");
                out.write("phase           all_ms    other_ms    slow_ms    delta_ms\n");
                for(int k=0;k<PHASES.length;k++){
                    long rest=0,late=0;
                    for(int i=0;i<n;i++){if(bad[i])late+=d[k][i];else rest+=d[k][i];}
                    double avg=(rest+late)/1e6/n,b=late/1e6/tail;
                    if(n==tail)out.write(fmt("%-13s %8.3f          n/a %9.3f        n/a%n",PHASES[k],avg,b));
                    else {double a=rest/1e6/(n-tail);out.write(fmt("%-13s %8.3f %11.3f %10.3f %+10.3f%n",PHASES[k],avg,a,b,b-a));}
                }
                out.write("CPU / GPU signals (ms). Render thread CPU time excludes blocking. GPU interval covers GameRenderer.render only.\n");
                double[] means=new double[2]; boolean valid=true;
                for(int idx=CPU;idx<=GPU;idx++){
                    long all=0,late=0;int count=0,seen=0;
                    for(int i=0;i<n;i++){
                        long v=d[idx][i];if(v<0)continue;
                        all+=v;count++;if(bad[i]){late+=v;seen++;}
                    }
                    means[idx-CPU]=seen>0?(double)late/seen:0;
                    valid &= seen>=3 && seen*5>=tail*4;
                    out.write(COLUMNS[idx]+" valid="+count+"/"+n+" tail="+seen+"/"+tail+" all_ms="+
                        (count==0?"n/a":fmt("%.3f",all/1e6/count))+" slow_ms="+(seen==0?"n/a":fmt("%.3f",late/1e6/seen))+"\n");
                }
                double dt=(double)slow/tail;
                long resolution=Long.MAX_VALUE;
                for(int i=0;i<n;i++)if(d[CPU][i]>0)resolution=Math.min(resolution,d[CPU][i]);
                boolean coarse=resolution>=4_000_000;
                if(coarse)out.write("CPU 计时粒度较粗或不可用，请参考整体平均和 spark。CPU timer too coarse or unavailable for individual frames.\n");
                String hint=!valid?"证据不足 / insufficient CPU or GPU timing":
                    !coarse && means[0]>=dt*.70 && means[1]<dt*.6?"优先查渲染线程 CPU 热点 / inspect render-thread CPU":
                    means[1]>=dt*.75 && (coarse || means[0]<dt*.55)?"优先查 GPU 绘制及驱动等待 / inspect GPU and driver waits":
                    "负载混合或等待，结合 spark 和阶段表核对 / mixed or waiting, check spark and phase table";
                out.write("慢帧排查方向（启发式） / Heuristic: "+hint+"\n");
                out.write("最慢帧 / Worst frames. Match epoch_ms with local spark. Heap changes alone do not prove GC.\n");
                for(int j=0;j<Math.min(n,12);j++){
                    int i=frames[j];
                    out.write("#"+i+" epoch_ms="+d[PHASES.length][i]);
                    for(int k=0;k<PHASES.length;k++)out.write(fmt(" %s=%.2f",PHASES[k],d[k][i]/1e6));
                    for(int k=PHASES.length+2;k<COLUMNS.length;k++)out.write(" "+COLUMNS[k]+"="+d[k][i]);
                    out.newLine();
                }
            }
            return headline;
        }catch(IOException err){throw new UncheckedIOException(err);}
    }
}


/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-meter
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-meter/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
