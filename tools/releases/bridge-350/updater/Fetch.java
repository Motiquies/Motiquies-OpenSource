package org.motiquies.update;
import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.*;
import java.security.*;
import javax.net.ssl.HttpsURLConnection;

// Signed ranges, from the same hosts as the normal launcher download.
public final class Fetch {
    static final String[] sites={"https://mc.yzstu.top/downloads/","https://motiquies.yuchan.moe/downloads/"};
    private static String hash(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    private static void require(boolean condition)throws IOException{if(!condition)throw new IOException("unexpected download data");}
    private static void enabled(Path root)throws IOException{
        if(Thread.currentThread().isInterrupted()||!UpdatePreference.enabled(root))throw new InterruptedIOException("paused");
    }
    private static int remaining(long until)throws IOException{
        long ms=(until-System.nanoTime())/1000000;
        if(ms<=0)throw new InterruptedIOException("transfer time limit");
        return (int)Math.min(ms,4000);
    }
    private static byte[] request(Path root,String base,String[] v,long until,String archive,java.util.function.LongConsumer notice)throws Exception {
        int off=Integer.parseInt(v[2]),size=Integer.parseInt(v[3]),expected=Integer.parseInt(v[4]);
        boolean external=v[0].equals("mods/kaleidoscopedoll-1.4.2-neoforge+mc1.21.1.jar") && v[1].equals("f802743a879892b7d62210e43a1f25f46e7f4f94852ff1b531d8affb23da2951");
        if(external)require(expected==3744886 && size==expected && off==0);
        require(size>0&&size<=67108864&&expected>0&&expected<=67108864);
        String range="bytes="+off+"-"+((long)off+size-1);
        URI url=URI.create(external?base:base+archive);
        var con=(HttpURLConnection)url.toURL().openConnection();
        con.setUseCaches(false);con.setConnectTimeout(remaining(until));con.setReadTimeout(external?15000:remaining(until));con.setInstanceFollowRedirects(false);
        con.setRequestProperty("User-Agent","Motiquies/1.0");
        con.setRequestProperty("Accept-Encoding","identity");
        if(!external)con.setRequestProperty("Range",range);
        try {
            int code=con.getResponseCode();if(code!=(external?200:206))throw new IOException("HTTP_"+code);
            if(!external)require(("bytes "+range.substring(6)+"/"+v[5]).equals(con.getHeaderField("Content-Range")));
            byte[] raw;
            try(var in=con.getInputStream()){
                var out=new ByteArrayOutputStream(size);
                byte[] buf=new byte[16384];
                for(int n;(n=in.read(buf))!=-1;){remaining(until);enabled(root);require(n+out.size()<=size);out.write(buf,0,n);notice.accept(out.size());}
                raw=out.toByteArray();require(raw.length==size);
            }
            if(!external){
                Inflater inflater=new Inflater(true);
                try(var in=new InflaterInputStream(new ByteArrayInputStream(raw),inflater)){
                    raw=in.readNBytes(expected+1);require(inflater.finished());
                }finally{inflater.end();}
            }
            if(raw.length!=expected||!hash(raw).equals(v[1]))throw new IOException("invalid payload");
            return raw;
        }finally{con.disconnect();}
    }
    static void stage(Path game, List<String[]> rows, String version) throws Exception {
        transfer(game, rows, version, null);
    }

    /** Keep progress specific to the current transfer, including after a failed mirror. */
    static void transfer(Path game, List<String[]> rows, String version,
                         java.util.function.Consumer<String> sink) throws Exception {
        Path d = game.resolve(".motiquies-update");
        boolean warm = sink != null;
        long bytes = 0, done = 0, total = 0;
        int count = 0, index = 0;
        for (var r : rows) if (!r[2].equals("-")) {
            total += Long.parseLong(r[4]); count++;
        }
        long until = System.nanoTime() + (warm ? 180L : 100L) * 1000000000L;
        var preferred = new ArrayList<>(List.of(sites));
        for (var r : rows) {
            if (r[2].equals("-")) continue;
            enabled(game);
            String[] v = {r[0],r[2],r[3],r[4],r[5],r[6]};
            int expected = Integer.parseInt(v[4]);
            int size = Integer.parseInt(v[3]);
            require(expected > 0 && expected <= 67108864 && size > 0 && size <= 67108864);
            final String tag = "DOWNLOAD " + (++index) + " " + count + " " + total + " ";
            final long offset = done;
            final long[] last = {0};
            java.util.function.LongConsumer progress = n -> {
                if (warm && (n == 0 || n == size || System.nanoTime() - last[0] > 65000000L)) {
                    last[0] = System.nanoTime();
                    sink.accept(tag + (offset + n));
                }
            };
            progress.accept(0);
            Path target = warm ? Prefetch.dir(d).resolve(v[1]) : d.resolve("stage").resolve(v[0]).normalize();
            require(v[1].matches("[0-9a-f]{64}"));
            require(warm || (target.startsWith(d.resolve("stage")) && !v[0].contains("..")));
            for (Path p = target; !p.equals(game); p = p.getParent()) require(!Files.isSymbolicLink(p));
            boolean staged = Files.isRegularFile(target, LinkOption.NOFOLLOW_LINKS)
                && Files.size(target) == expected && Guards.digest(target).equals(v[1]);
            if (!staged) {
                byte[] data = !warm && Prefetch.TARGET.equals(version) ? Prefetch.cached(d,v[1],expected) : null;
                if (data == null) {
                    boolean doll = v[0].equals("mods/kaleidoscopedoll-1.4.2-neoforge+mc1.21.1.jar")
                        && v[1].equals("f802743a879892b7d62210e43a1f25f46e7f4f94852ff1b531d8affb23da2951");
                    IOException lastError = null;
                    int route = 0;
                    for (String origin : doll ? List.of(
                        "https://mediafilez.forgecdn.net/files/9019/449/kaleidoscopedoll-1.4.2-neoforge%2Bmc1.21.1.jar",
                        "https://cdn.modrinth.com/data/vQLjjxNs/versions/iRKxsLXR/kaleidoscopedoll-1.4.2-neoforge%2Bmc1.21.1.jar")
                        : List.copyOf(preferred)) {
                        enabled(game);
                        route++;
                        try {
                            data = request(game,origin,v,until,"Motiquies-"+version+"-CurseForge.zip",progress);
                            bytes += size;
                            break;
                        } catch (IOException ex) {
                            lastError = ex;
                            Boot.log(d,"file "+index+" route "+route+" "+Boot.reason(ex));
                            if (preferred.remove(origin)) preferred.add(origin);
                            progress.accept(0);
                        }
                    }
                    if (data == null) throw lastError;
                }
                require(data.length == expected && hash(data).equals(v[1]));
                enabled(game);
                Files.createDirectories(target.getParent());
                Boot.write(target,data);
                require(Guards.digest(target).equals(v[1]));
            }
            progress.accept(size);
            done += size;
            if (!warm) System.out.println("Motiquies "+version+" verified "+index+"/"+count+" ("+done+"/"+total+" bytes)");
        }
        enabled(game);
        Boot.log(d, (warm ? "prefetch" : "stage") + " verified " + count + " files, received " + bytes);
    }
}
