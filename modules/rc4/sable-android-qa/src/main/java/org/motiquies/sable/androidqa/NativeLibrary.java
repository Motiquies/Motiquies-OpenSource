package org.motiquies.sable.androidqa;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.OpenOption;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Properties;
import java.util.regex.Pattern;

public final class NativeLibrary {
   private static final String APP = "com.movtery.zalithlauncher.v2";
   private static final String PRIVATE_ROOT = "/data/(?:data|user/[0-9]+)/" + Pattern.quote("com.movtery.zalithlauncher.v2") + "/";
   private static final Pattern PRIVATE_PATH;
   private static final Pattern PRIVATE_CACHE;
   private static final String RESOURCE_ROOT = "/motiquies/sable/androidqa/";
   private static final int MAX_LIBRARY_BYTES = 3145728;

   private NativeLibrary() {
   }

   static boolean enabled(String var0, String var1, String var2, String var3) {
      if (var0.startsWith("Android-") && var1 != null && !var1.isBlank() && isPrivateCache(var3)) {
         for(String var7 : var2.split(":")) {
            if (PRIVATE_PATH.matcher(var7).lookingAt()) {
               return true;
            }
         }

         return false;
      } else {
         return false;
      }
   }

   private static boolean isPrivateCache(String var0) {
      return PRIVATE_CACHE.matcher(var0).matches();
   }

   static String abi(String var0) throws IOException {
      String var10000;
      switch (var0) {
         case "aarch64":
         case "arm64":
            var10000 = "arm64-v8a";
            break;
         case "amd64":
         case "x86_64":
            var10000 = "x86_64";
            break;
         default:
            throw new IOException("Unsupported Android ABI for Sable Rapier: " + var0);
      }

      return var10000;
   }

   static byte[] verifiedBinary(String var0) throws IOException {
      Properties var1 = new Properties();
      InputStream var2 = resource("/motiquies/sable/androidqa/sha256.properties");

      try {
         var1.load(var2);
      } catch (Throwable var7) {
         if (var2 != null) {
            try {
               var2.close();
            } catch (Throwable var6) {
               var7.addSuppressed(var6);
            }
         }

         throw var7;
      }

      if (var2 != null) {
         var2.close();
      }

      var2 = resource("/motiquies/sable/androidqa/" + var0 + "/libsable_rapier.so");

      byte[] var4;
      try {
         byte[] var3 = var2.readNBytes(3145729);
         if (var3.length > 3145728 || !sha256(var3).equals(var1.getProperty(var0))) {
            throw new IOException("Embedded Sable Rapier failed SHA-256 verification for " + var0);
         }

         var4 = var3;
      } catch (Throwable var8) {
         if (var2 != null) {
            try {
               var2.close();
            } catch (Throwable var5) {
               var8.addSuppressed(var5);
            }
         }

         throw var8;
      }

      if (var2 != null) {
         var2.close();
      }

      return var4;
   }

   public static Path prepare() {
      try {
         Path var0 = Path.of(System.getProperty("java.io.tmpdir")).toRealPath();
         if (!isPrivateCache(var0.toString())) {
            throw new IOException("Sable Rapier requires the private Zalith cache directory");
         } else {
            byte[] var1 = verifiedBinary(abi(System.getProperty("os.arch")));
            Path var2 = Files.createTempFile(var0, "motiquies-sable-rapier-", ".so", PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            var2.toFile().deleteOnExit();
            Files.write(var2, var1, new OpenOption[0]);
            return var2;
         }
      } catch (IOException var3) {
         throw new UncheckedIOException("Could not prepare Android Sable Rapier", var3);
      }
   }

   private static InputStream resource(String var0) throws IOException {
      InputStream var1 = NativeLibrary.class.getResourceAsStream(var0);
      if (var1 == null) {
         throw new IOException("Missing Sable Rapier resource " + var0);
      } else {
         return var1;
      }
   }

   private static String sha256(byte[] var0) {
      try {
         return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(var0));
      } catch (NoSuchAlgorithmException var2) {
         throw new IllegalStateException("JVM SHA-256 support is missing", var2);
      }
   }

   static {
      PRIVATE_PATH = Pattern.compile(PRIVATE_ROOT);
      PRIVATE_CACHE = Pattern.compile(PRIVATE_ROOT + "cache/?");
   }
}
