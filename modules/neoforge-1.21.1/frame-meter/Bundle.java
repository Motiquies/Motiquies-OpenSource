package moe.motiquies.meter;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.Consumer;
import java.util.zip.*;
import java.nio.file.*;
import java.io.IOException;

/** Only consider a new, stable, local profile from the expected completion window. */
final class Bundle {
    static Set<Path> list(Path root)throws IOException{
        Path dir=root.resolve("config/spark");
        if(!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS)||Files.isSymbolicLink(dir.getParent()))return Set.of();
        try(var files=Files.list(dir)){
            return files.filter(p->p.getFileName().toString().matches("profile-[0-9_.-]+\\.sparkprofile"))
                .filter(p->Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)).collect(java.util.stream.Collectors.toSet());
        }
    }
    static void schedule(Path root,long start,Set<Path> before,Consumer<String> done){
        if(before==null){done.accept("separate");return;}
        check(root,start,before,done,null,-1,-1,0,Math.max(0,start+71000-System.currentTimeMillis()));
    }
    private static void check(Path root,long start,Set<Path> before,Consumer<String> done,
                              Path last,long priorSize,long priorTime,int attempt,long delay){
        CompletableFuture.delayedExecutor(delay,TimeUnit.MILLISECONDS).execute(()->{
            try{
                var candidates=new HashSet<>(list(root));candidates.removeAll(before);
                if(candidates.size()>1){done.accept("separate");return;}
                boolean retry=attempt<22 && System.currentTimeMillis()-start<92000;
                if(candidates.isEmpty()){
                    if(retry)check(root,start,before,done,null,-1,-1,attempt+1,1000);
                    else done.accept("separate");
                    return;
                }
                Path p=candidates.iterator().next();
                long dt=Files.getLastModifiedTime(p).toMillis()-start,size=Files.size(p);
                if(dt<69000||dt>90000||size>64L*1024*1024){done.accept("separate");return;}
                if(size<1||!p.equals(last)||size!=priorSize||dt!=priorTime){
                    if(retry)check(root,start,before,done,p,size,dt,attempt+1,1000);
                    else done.accept("separate");
                    return;
                }
                Path dir=root.resolve("motiquies-bench");
                String base="bench-"+start;
                Path tmp=Files.createTempFile(dir,"session-",".part");
                try{
                    try(var out=new ZipOutputStream(Files.newOutputStream(tmp))){
                        for(Path src:List.of(dir.resolve(base+".txt"),dir.resolve(base+".csv"),p)){
                            if(!Files.isRegularFile(src,LinkOption.NOFOLLOW_LINKS))throw new IOException("missing file");
                            out.putNextEntry(new ZipEntry(src.getFileName().toString()));
                            Files.copy(src,out);out.closeEntry();
                        }
                    }
                    var latest=new HashSet<>(list(root));latest.removeAll(before);
                    if(!latest.equals(candidates)||size!=Files.size(p)||dt!=Files.getLastModifiedTime(p).toMillis()-start){
                        done.accept("separate");return;
                    }
                    Files.move(tmp,dir.resolve(base+".zip"));
                    done.accept(base+".zip");
                }finally{Files.deleteIfExists(tmp);}
            }catch(IOException|RuntimeException ex){done.accept("separate");}
        });
    }
}
