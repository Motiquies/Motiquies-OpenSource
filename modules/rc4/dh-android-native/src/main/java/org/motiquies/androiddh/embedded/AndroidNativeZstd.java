package org.motiquies.androiddh.embedded;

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
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class AndroidNativeZstd {
   public static final String DISABLED = "motiquies.dh.android.zstd.disabled";
   private static final String RESOURCES = "/motiquies/dh/zstd/1.5.7-6/";
   private static final String LIBRARY = "libzstd-jni_dh-1.5.7-6.so";
   private static final Pattern APP_CACHE = Pattern.compile("/data/(?:data|user/[0-9]+)/([A-Za-z0-9_.]+)/cache/?");
   private static final int MAX_LIBRARY_BYTES = 2097152;

   private AndroidNativeZstd() {
   }

   static boolean enabled(String var0, String var1, String var2, String var3, boolean var4) {
      if (!var4 && var0.startsWith("Android-") && var1 != null && !var1.isBlank()) {
         Matcher var5 = APP_CACHE.matcher(var3);
         if (!var5.matches()) {
            return false;
         } else {
            Pattern var6 = Pattern.compile("/data/(?:data|user/[0-9]+)/" + Pattern.quote(var5.group(1)) + "/.+");

            for(String var10 : var2.split(":")) {
               if (var6.matcher(var10).matches()) {
                  return true;
               }
            }

            return false;
         }
      } else {
         return false;
      }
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
            throw new IOException("Unsupported Android architecture for DH Zstd: " + var0);
      }

      return var10000;
   }

   static byte[] verifiedNative(String var0) throws IOException {
      Properties var1 = new Properties();
      InputStream var2 = resource("/motiquies/dh/zstd/1.5.7-6/sha256.properties");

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

      var2 = resource("/motiquies/dh/zstd/1.5.7-6/" + var0 + "/libzstd-jni_dh-1.5.7-6.so");

      byte[] var4;
      try {
         byte[] var3 = var2.readNBytes(2097153);
         if (var3.length > 2097152 || !sha256(var3).equals(var1.getProperty(var0))) {
            throw new IOException("Embedded DH Zstd failed SHA-256 verification for " + var0);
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
         if (!APP_CACHE.matcher(var0.toString()).matches()) {
            throw new IOException("The DH Zstd library requires the launcher's private Android cache");
         } else {
            byte[] var1 = verifiedNative(abi(System.getProperty("os.arch")));
            Path var2 = Files.createTempFile(var0, "motiquies-dh-zstd-1.5.7-6-", ".so", PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));

            try {
               Files.write(var2, var1, new OpenOption[0]);
            } catch (IOException var6) {
               try {
                  Files.deleteIfExists(var2);
               } catch (IOException var5) {
                  var6.addSuppressed(var5);
               }

               throw var6;
            }

            var2.toFile().deleteOnExit();
            return var2;
         }
      } catch (IOException var7) {
         throw new UncheckedIOException("Could not prepare DH Zstd 1.5.7-6 for Android", var7);
      }
   }

   private static InputStream resource(String var0) throws IOException {
      InputStream var1 = AndroidNativeZstd.class.getResourceAsStream(var0);
      if (var1 == null) {
         throw new IOException("Missing DH Zstd resource: " + var0);
      } else {
         return var1;
      }
   }

   private static String sha256(byte[] var0) {
      try {
         return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(var0));
      } catch (NoSuchAlgorithmException var2) {
         throw new IllegalStateException("The JVM does not provide SHA-256", var2);
      }
   }
}
