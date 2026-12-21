/*
 * First-party Motiquies Android DH compatibility wrapper (recovered from our
 * own published QA JAR; see ../../../../../../PROVENANCE.md). The zstd-jni-DH
 * native libraries are external locked inputs packed into resources at build
 * time; this class only validates and stages them.
 */
package org.motiquies.androiddh.embedded;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Properties;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Locates, verifies and stages the embedded Android {@code zstd-jni-DH}
 * 1.5.7-6 native library for Distant Horizons. Android only: the library must
 * sit in a launcher-private cache directory and appear in the SHA-256 manifest
 * bundled next to it in resources.
 */
public final class AndroidNativeZstd {
   /** System property that disables the embedded Zstd replacement entirely. */
   public static final String DISABLED = "motiquies.dh.android.zstd.disabled";
   private static final String RESOURCES = "/motiquies/dh/zstd/1.5.7-6/";
   private static final String LIBRARY = "libzstd-jni_dh-1.5.7-6.so";
   // Captures the launcher package from its cache directory, e.g.
   // /data/user/0/<package>/cache/ or /data/data/<package>/cache.
   private static final Pattern APP_CACHE = Pattern.compile(
         "/data/(?:data|user/[0-9]+)/([A-Za-z0-9_.]+)/cache/?");
   private static final int MAX_LIBRARY_BYTES = 2097152; // 2 MiB cap before hashing

   private AndroidNativeZstd() {
   }

   /**
    * Returns true when enabled on Android with a renderer, a private app cache
    * directory, and at least one library-path entry under the same package.
    */
   static boolean enabled(String osVersion, String renderer, String libraryPath,
         String tmpDir, boolean disabled) {
      if (!disabled && osVersion.startsWith("Android-") && renderer != null && !renderer.isBlank()) {
         Matcher cache = APP_CACHE.matcher(tmpDir);
         if (!cache.matches()) {
            return false;
         } else {
            Pattern packagePath = Pattern.compile(
                  "/data/(?:data|user/[0-9]+)/" + Pattern.quote(cache.group(1)) + "/.+");

            for (String entry : libraryPath.split(":")) {
               if (packagePath.matcher(entry).matches()) {
                  return true;
               }
            }

            return false;
         }
      } else {
         return false;
      }
   }

   /** Maps JVM {@code os.arch} values to the Android ABI resource directory. */
   static String abi(String osArch) throws IOException {
      String abi;
      switch (osArch) {
         case "aarch64":
         case "arm64":
            abi = "arm64-v8a";
            break;
         case "amd64":
         case "x86_64":
            abi = "x86_64";
            break;
         default:
            throw new IOException("Unsupported Android architecture for DH Zstd: " + osArch);
      }

      return abi;
   }

   /**
    * Reads the embedded library for {@code abi} and verifies it against the
    * manifest entry in {@code sha256.properties}. Reading one extra byte lets
    * us reject overly large resources without loading all of them.
    */
   static byte[] verifiedNative(String abi) throws IOException {
      Properties hashes = new Properties();
      try (InputStream manifest = resource(RESOURCES + "sha256.properties")) {
         hashes.load(manifest);
      }

      try (InputStream stream = resource(RESOURCES + abi + "/" + LIBRARY)) {
         byte[] candidate = stream.readNBytes(MAX_LIBRARY_BYTES + 1);
         if (candidate.length > MAX_LIBRARY_BYTES
               || !sha256(candidate).equals(hashes.getProperty(abi))) {
            throw new IOException("Embedded DH Zstd failed SHA-256 verification for " + abi);
         }

         return candidate;
      }
   }

   /**
    * Verifies and writes the native library to a private temporary file in the
    * launcher cache, returning its path. On write failure the partial file is
    * removed; on success it is deleted when the JVM exits.
    */
   public static Path prepare() {
      try {
         Path tmpDir = Path.of(System.getProperty("java.io.tmpdir")).toRealPath();
         if (!APP_CACHE.matcher(tmpDir.toString()).matches()) {
            throw new IOException("The DH Zstd library requires the launcher's private Android cache");
         } else {
            byte[] binary = verifiedNative(abi(System.getProperty("os.arch")));
            Path library = Files.createTempFile(tmpDir, "motiquies-dh-zstd-1.5.7-6-", ".so",
                  PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));

            try {
               Files.write(library, binary);
            } catch (IOException failure) {
               try {
                  Files.deleteIfExists(library);
               } catch (IOException closeFailure) {
                  failure.addSuppressed(closeFailure);
               }

               throw failure;
            }

            library.toFile().deleteOnExit();
            return library;
         }
      } catch (IOException failure) {
         throw new UncheckedIOException("Could not prepare DH Zstd 1.5.7-6 for Android", failure);
      }
   }

   private static InputStream resource(String name) throws IOException {
      InputStream stream = AndroidNativeZstd.class.getResourceAsStream(name);
      if (stream == null) {
         throw new IOException("Missing DH Zstd resource: " + name);
      } else {
         return stream;
      }
   }

   private static String sha256(byte[] data) {
      try {
         return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(data));
      } catch (NoSuchAlgorithmException failure) {
         throw new IllegalStateException("The JVM does not provide SHA-256", failure);
      }
   }
}
