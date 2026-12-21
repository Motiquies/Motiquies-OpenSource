// SPDX-License-Identifier: GPL-3.0-only
package com.mapsyncer.server;
import java.nio.file.*;
import java.util.*;
public class ScanCheck {
    public static void main(String[] args) throws Exception {
        var dir = Path.of(args[0]);
        var sub = Files.createDirectory(dir.resolve("dim"));
        var valid = Files.write(sub.resolve("53_-26.zip"),new byte[0]);
        Files.write(sub.resolve("pending.zip.tmp"),new byte[0]);
        Files.createDirectory(sub.resolve("not-file.zip"));
        var second = Files.write(sub.resolve("53_-25.zip"),new byte[0]);
        var visitor = new RegionFiles(dir,false);
        if (visitor.visitFileFailed(sub,new NoSuchFileException("tmp"))!=FileVisitResult.CONTINUE) throw new AssertionError();
        try { visitor.visitFileFailed(sub,new AccessDeniedException("denied"));throw new AssertionError(); } catch(AccessDeniedException expected){}
        try { RegionFiles.scan(dir.resolve("missing"),false);throw new AssertionError(); } catch(NoSuchFileException expected){}
        if (RegionFiles.scan(dir,true).size()!=1)throw new AssertionError();
        Thread writer = new Thread(()->{
            try {
                for(int i=0;i<600;i++){
                    var f=Files.write(sub.resolve(i+".part"),new byte[0]); Files.delete(f);
                }
            } catch(Exception e) { throw new RuntimeException(e); }
        });
        var failure=new java.util.concurrent.atomic.AtomicReference<Throwable>();
        writer.setUncaughtExceptionHandler((t,e)->failure.set(e));
        writer.start();
        for(int i=0;i<600;i++)if(!Set.copyOf(RegionFiles.scan(dir,false)).equals(Set.of(valid,second)))throw new AssertionError(i);
        writer.join();
        if(failure.get()!=null)throw new AssertionError(failure.get());
        System.out.println("PASS 600 concurrent scans, transient entries, access denied, missing root, first hit");
    }
}
