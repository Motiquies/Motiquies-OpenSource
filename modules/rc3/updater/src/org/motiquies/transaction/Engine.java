package org.motiquies.transaction;
import java.nio.file.*;
import java.nio.channels.*;
import java.io.*;
import java.security.*;
import java.util.*;
import static java.nio.file.StandardCopyOption.*;
import static java.nio.file.StandardOpenOption.*;

// Journal v1. No user data outside the signed plan is part of the transaction.
public final class Engine {
    public static String slot(){return "MQ1";}
    static String digest(Path file)throws Exception {
        if(!Files.exists(file,LinkOption.NOFOLLOW_LINKS))return "-";
        if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS))throw new IOException("nonregular");
        MessageDigest md=MessageDigest.getInstance("SHA-256");
        try(var in=Files.newInputStream(file)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}
        return HexFormat.of().formatHex(md.digest());
    }
    static Path file(Path root,String name)throws Exception {
        if(!name.matches("(mods/|kubejs/|licenses/)[a-zA-Z0-9._+/\\-]+")||name.contains(".."))throw new IOException("path");
        Path f=root.resolve(name).normalize();
        if(!f.startsWith(root))throw new IOException("path");
        for(Path p=f;!p.equals(root);p=p.getParent())if(Files.isSymbolicLink(p))throw new IOException("linked");
        return f;
    }
    static void flag(Path p)throws Exception {
        try(var ch=FileChannel.open(p,CREATE_NEW,WRITE)){ch.force(true);}
    }
    static void move(Path a,Path b)throws Exception {
        Files.createDirectories(b.getParent());
        if(Files.exists(b,LinkOption.NOFOLLOW_LINKS))throw new IOException("destination changed");
        Files.move(a,b,ATOMIC_MOVE);
    }
    public static void recover(Path root, List<String[]> rows)throws Exception {
        Path d=root.resolve(".motiquies-update");
        for(var v:rows.reversed()){
            Path live=file(root,v[0]), backup=file(d.resolve("backup"),v[0]), src=file(d.resolve("stage"),v[0]);
            if(!v[2].equals("-")&&!Files.exists(src)&&digest(live).equals(v[2]))move(live,src);
            if(!v[1].equals("-")&&digest(backup).equals(v[1])&&digest(live).equals("-"))move(backup,live);
            if(!digest(live).equals(v[1]))throw new IOException("unresolved edit "+v[0]);
        }
        Files.deleteIfExists(d.resolve("committed"));
        if(!Files.exists(d.resolve("hold")))flag(d.resolve("hold"));
        Files.deleteIfExists(d.resolve("pending"));
    }
    public static List<String[]> readJournal(Path root)throws Exception {
        var rows=new ArrayList<String[]>();
        for(var line:Files.readAllLines(root.resolve(".motiquies-update/journal.tsv"))){
            var r=line.split("\t");
            if(r.length!=3||!r[1].matches("-|[0-9a-f]{64}")||!r[2].matches("-|[0-9a-f]{64}"))throw new IOException("journal");
            file(root,r[0]);rows.add(r);
        }
        if(rows.isEmpty())throw new IOException("missing journal");
        return rows;
    }
    public static String apply(Path root,List<String[]> rows,String target)throws Exception{
        Path d=root.resolve(".motiquies-update");
        StringBuilder journal=new StringBuilder();
        for(var v:rows){
            if(!digest(file(root,v[0])).equals(v[1]))return "A conflict";
            if(!digest(file(d.resolve("stage"),v[0])).equals(v[2]))return "A corrupt";
            if(Files.exists(file(d.resolve("backup"),v[0])))return "A stale backup";
            journal.append(v[0]).append("\t").append(v[1]).append("\t").append(v[2]).append("\n");
        }
        Files.writeString(d.resolve("journal.tsv"),journal);
        try(var f=FileChannel.open(d.resolve("journal.tsv"),WRITE)){f.force(true);}
        if(Files.exists(d.resolve("healthy")))return "A stale receipt";
        Path temp=Files.createTempFile(d,"intent",".tmp"); Files.writeString(temp,target+"\n"); try(var fc=FileChannel.open(temp,WRITE)){fc.force(true);} Files.move(temp,d.resolve("pending"),ATOMIC_MOVE);
        try{
            for(var v:rows){
                Path live=file(root,v[0]);
                if(!digest(live).equals(v[1]))throw new IOException("changed during commit");
                if(!v[1].equals("-"))move(live,file(d.resolve("backup"),v[0]));
                if(!v[2].equals("-"))move(file(d.resolve("stage"),v[0]),live);
                if(!digest(live).equals(v[2]))throw new IOException("verify");
            }
            flag(d.resolve("committed"));return slot()+" applied";
        }catch(Exception ex){recover(root,rows);return "A restored "+ex;}
    }
}