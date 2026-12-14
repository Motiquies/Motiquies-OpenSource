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
    private static byte[] request(Path root,String base,String[] v,long until,String archive)throws Exception {
        int off=Integer.parseInt(v[2]),size=Integer.parseInt(v[3]),expected=Integer.parseInt(v[4]);
        boolean external=off<0;
        require(size>0&&size<=67108864&&expected>0&&expected<=67108864);
        String range="bytes="+off+"-"+((long)off+size-1);
        URI url=URI.create(base+archive);
        var con=(HttpURLConnection)url.toURL().openConnection();
        con.setConnectTimeout(remaining(until));con.setReadTimeout(remaining(until));con.setInstanceFollowRedirects(false);
        con.setRequestProperty("User-Agent","Motiquies/1.0");
        con.setRequestProperty("Accept-Encoding","identity");
        if(!external)con.setRequestProperty("Range",range);
        try {
            require(con.getResponseCode()==(external?200:206));
            if(!external)require(("bytes "+range.substring(6)+"/"+v[5]).equals(con.getHeaderField("Content-Range")));
            byte[] raw;
            try(var in=con.getInputStream()){
                var out=new ByteArrayOutputStream(size);
                byte[] buf=new byte[16384];
                for(int n;(n=in.read(buf))!=-1;){remaining(until);enabled(root);require(n+out.size()<=size);out.write(buf,0,n);}
                raw=out.toByteArray();require(raw.length==size);
            }
            if(!external){
                Inflater inflater=new Inflater(true);
                try(var in=new InflaterInputStream(new ByteArrayInputStream(raw),inflater)){
                    raw=in.readNBytes(expected+1);require(inflater.finished());
                }finally{inflater.end();}
            }
            require(raw.length==expected&&hash(raw).equals(v[1]));
            return raw;
        }finally{con.disconnect();}
    }
    static void stage(Path game,List<String[]> rows,String version)throws Exception{
        Path d=game.resolve(".motiquies-update");
        long bytes=0,until=System.nanoTime()+85000000000L;
        var preferred=new ArrayList<>(List.of(sites));
        for(var r:rows){
            if(r[2].equals("-"))continue;
            String[] v={r[0],r[2],r[3],r[4],r[5],r[6]};
            Path f=game.resolve(".motiquies-update/stage").resolve(v[0]).normalize();
            require(f.startsWith(d.resolve("stage"))&&!v[0].contains(".."));
            for(Path p=f;!p.equals(game);p=p.getParent())require(!Files.isSymbolicLink(p));
            enabled(game);
            if(Files.exists(f)){
                if(Files.size(f)==Long.parseLong(v[4])&&hash(Files.readAllBytes(f)).equals(v[1]))continue;
                Files.move(f,d.resolve("invalid-"+UUID.randomUUID()));
            }
            byte[] data=null;
            for(String origin:List.copyOf(preferred)){
                enabled(game);
                try{data=request(game,origin,v,until,"Motiquies-"+version+"-CurseForge.zip");break;}
                catch(IOException ex){if(preferred.remove(origin))preferred.add(origin);}
            }
            if(data==null)throw new IOException("no verified response");
            enabled(game);
            Files.createDirectories(f.getParent());var tmp=Files.createTempFile(d,"part-", ".pending");
            try{
                Files.write(tmp,data);
                enabled(game);
                Files.move(tmp,f,StandardCopyOption.ATOMIC_MOVE);
            }finally{Files.deleteIfExists(tmp);}
            bytes+=Long.parseLong(v[3]);
        }
        enabled(game);
        Boot.log(d,"received "+bytes);
    }
}
