package org.motiquies.update;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import java.io.*;
import java.util.zip.*;
import java.nio.charset.StandardCharsets;
public final class Guards {
    static final String CONFIG="kubejs/config/client.json";
    static Set<String> ID=Set.of();
    static void check(boolean ok,String msg)throws IOException{if(!ok)throw new IOException(msg);}
    static void extra(Path jar)throws Exception {
        try(var z=new ZipFile(jar.toFile())){
            boolean found=false;
            for(String name:List.of("META-INF/neoforge.mods.toml","META-INF/mods.toml","fabric.mod.json")){
                var e=z.getEntry(name);if(e==null)continue;
                check(e.getSize()>0&&e.getSize()<256000,"metadata");
                String raw;
                try(var in=z.getInputStream(e)){raw=new String(in.readNBytes(256000),StandardCharsets.UTF_8);}
                var m=Pattern.compile(name.startsWith("fabric")?"\"id\"\\s*:\\s*\"([a-z0-9_-]+)\"":"(?m)^\\s*modId\\s*=\\s*['\"]([a-z0-9_-]+)['\"]").matcher(raw);
                while(m.find()){check(!ID.contains(m.group(1)),"overlapping ID");found=true;}
            }
            check(found,"unknown extra jar");
            check(z.getEntry("META-INF/services/net.neoforged.neoforgespi.locating.IModFileCandidateLocator")==null,"early locator");
        }
    }
    static String digest(Path p)throws Exception{
        if(Files.notExists(p,LinkOption.NOFOLLOW_LINKS))return "-";
        check(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"non-regular path");
        var md=java.security.MessageDigest.getInstance("SHA-256");
        try(var s=Files.newInputStream(p)){s.transferTo(new java.security.DigestOutputStream(OutputStream.nullOutputStream(),md));}
        return HexFormat.of().formatHex(md.digest());
    }
    static List<String[]> prepare(Path root,List<String> plan,Map<String,String> base)throws Exception{
        var d=root.resolve(".motiquies-update");
        var rows=new ArrayList<String[]>();var paths=new HashSet<String>();long bytes=0;
        for(var line:plan){
            var r=line.split("\t");
            check(paths.add(r[0].toLowerCase(Locale.ROOT))&&r[0].matches("(mods/|kubejs/|licenses/)[a-zA-Z0-9._+/\\-]+")&&!r[0].contains(".."),"path");
            var f=root.resolve(r[0]);
            for(Path p=f;!p.equals(root);p=p.getParent())check(!Files.isSymbolicLink(p),"link");
            if(r[0].startsWith("mods/"))for(String suffix:List.of(".disabled",".disable",".old"))
                check(Files.notExists(root.resolve(r[0]+suffix)),"user disabled");
            String now=digest(f);
            if(!now.equals("-")&&now.equals(r[2]))continue;
            if(r[0].equals(CONFIG)&&!now.equals("-")&&!now.equals(r[1])){
                check(Files.size(f)<32768,"config too large");
                r[1]=now;
            }else check(now.equals(r[1]),"preexisting change");
            bytes+=Long.parseLong(r[5]);rows.add(r);
        }
        try(var mods=Files.list(root.resolve("mods"))){
            for(Path p:mods.toList()){
                String path="mods/"+p.getFileName();
                if(!path.toLowerCase(Locale.ROOT).endsWith(".jar")||path.equals("mods/motiquies-updater.jar"))continue;
                if(paths.contains(path.toLowerCase(Locale.ROOT)))continue;
                if(!digest(p).equals(base.get(path)))extra(p);
            }
        }
        check(Files.getFileStore(d).getUsableSpace()>bytes*2+16*1024*1024,"storage");
        return rows;
    }
    static void finish(Path root,List<String[]> rows,String source,String target)throws Exception{
        var d=root.resolve(".motiquies-update");
        for(var it=rows.iterator();it.hasNext();){
            var r=it.next();
            if(!r[0].equals(CONFIG))continue;
            String s=Files.readString(root.resolve(CONFIG));
            // Only flat JSON is accepted for this release. Leave all unknown fields verbatim.
            String q="\"(?:[^\"\\\\\\x00-\\x1f]|\\\\[\"\\\\/bfnrt])*\"";
            String value=q+"|true|false|null|-?(?:0|[1-9][0-9]*)(?:\\.[0-9]+)?";
            var m=Pattern.compile("\\s*\"([a-zA-Z0-9_-]+)\"\\s*:\\s*("+value+")\\s*([,}])").matcher(s);
            int at=s.indexOf('{'),start=-1,end=-1;
            check(at>=0&&s.substring(0,at).isBlank(),"config format");
            var keys=new HashSet<String>();at++;
            for(;;){
                check(m.region(at,s.length()).lookingAt()&&keys.add(m.group(1)),"unsafe config");
                if(m.group(1).equals("window_title")&&m.group(2).equals("\"Motiquies "+source+"\"")){
                    start=m.start(2);end=m.end(2);
                }
                at=m.end();if(m.group(3).equals("}"))break;
            }
            check(s.substring(at).isBlank(),"unexpected config");
            if(start<0){it.remove();continue;}
            byte[] b=(s.substring(0,start)+"\"Motiquies "+target+"\""+s.substring(end)).getBytes(StandardCharsets.UTF_8);
            Boot.write(d.resolve("stage").resolve(CONFIG),b);
            r[2]=Boot.hash(b);
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/updater
 * Purpose, provenance and license terms: see modules/rc3/updater/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
