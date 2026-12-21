package moe.motiquies.framepacing;

import java.nio.file.*;
import java.io.*;
import java.util.Properties;
import net.neoforged.fml.loading.FMLPaths;

public enum Tuning {
 DH, TRANSFORMS, PLACEMENT, TEXTURES, AMBIENT, MAP, RADAR, MAP_PROGRESS, COMBAT, ROSTER;
 public volatile boolean on;
 public boolean initial(){return this==DH || this==COMBAT;}
 private static final Path file=FMLPaths.CONFIGDIR.get().resolve("motiquies-performance.properties");
 private static final Properties config=new Properties();
 static {
    for(var t:values())t.on=t.initial();
    if(Files.isRegularFile(file)){
      try(var in=Files.newInputStream(file)){
        config.load(in);
        for(var t:values())t.on=Boolean.parseBoolean(config.getProperty(t.key(),Boolean.toString(t.initial())));
      }catch(IOException|IllegalArgumentException e){warn(e);}
    }
 }
 public String key(){return name().toLowerCase(java.util.Locale.ROOT);}
 private static void warn(Exception e){System.getLogger("Motiquies").log(System.Logger.Level.WARNING,"Cannot access "+file,e);}
 static synchronized void save(){
    try{
      Path tmp=Files.createTempFile(file.getParent(),"motiquies-performance-",".tmp");
      try{
        for(var t:values())config.setProperty(t.key(),Boolean.toString(t.on));
        try(var out=Files.newOutputStream(tmp)){config.store(out,"Motiquies client performance");}
        try{Files.move(tmp,file,StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);}
        catch(AtomicMoveNotSupportedException e){Files.move(tmp,file,StandardCopyOption.REPLACE_EXISTING);}
      }finally{Files.deleteIfExists(tmp);}
    }catch(IOException e){warn(e);}
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
