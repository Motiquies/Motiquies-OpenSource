package moe.motiquies.framepacing;
import java.io.File;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.HexFormat;
public final class CachePath {
 public static File resolve(Path instance,File original){
   Path p=original.toPath().toAbsolutePath().normalize();
   if(p.resolve("DistantHorizons.sqlite").toString().length()<=245)return original;
   Path root=instance.toAbsolutePath().normalize();
   if(!p.startsWith(root))return original;
   try{
    String id=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(root.relativize(p).toString().getBytes(StandardCharsets.UTF_8)),0,10);
    Path target=root.resolve(".dh").resolve(id);
    return target.toString().length()<p.toString().length()?target.toFile():original;
   }catch(NoSuchAlgorithmException e){throw new AssertionError(e);}
 }
}
