/*
 * First-party Motiquies Sable Android QA wrapper (recovered from our own
 * published QA JAR; see ../../../../PROVENANCE.md). Rapier's Android binary is
 * an external locked input that is packed into resources at build time; this
 * class only validates and stages it.
 */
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

/**
 * Platform checks and native-library staging for Sable's Rapier backend on
 * Android. A library is accepted only inside the Zalith launcher's private
 * cache directory, after verifying its embedded SHA-256 manifest entry; it is
 * then written to a private temporary file for {@code System.load}.
 */
public final class NativeLibrary {
   /** Zalith launcher v2 package name used to identify its private cache path. */
   private static final String APP = "com.movtery.zalithlauncher.v2";
   private static final String PRIVATE_ROOT = "/data/(?:data|user/[0-9]+)/"
         + Pattern.quote(APP) + "/";
   private static final Pattern PRIVATE_PATH;
   private static final Pattern PRIVATE_CACHE;
   private static final String RESOURCE_ROOT = "/motiquies/sable/androidqa/";
   private static final int MAX_LIBRARY_BYTES = 3145728; // 3 MiB cap before hashing

   private NativeLibrary() {
   }

   /** Returns true only on Android with a renderer and a private cache path. */
   static boolean enabled(String osVersion, String renderer, String libraryPath, String tmpDir) {
      if (osVersion.startsWith("Android-") && renderer != null && !renderer.isBlank()
            && isPrivateCache(tmpDir)) {
         for (String entry : libraryPath.split(":")) {
            if (PRIVATE_PATH.matcher(entry).lookingAt()) {
               return true;
            }
         }

         return false;
      } else {
         return false;
      }
   }

   private static boolean isPrivateCache(String tmpDir) {
      return PRIVATE_CACHE.matcher(tmpDir).matches();
   }

   /**
    * Maps JVM {@code os.arch} values to the Android ABI folder used in the
    * embedded resource layout.
    */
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
            throw new IOException("Unsupported Android ABI for Sable Rapier: " + osArch);
      }

      return abi;
   }

   /**
    * Reads and verifies {@code libsable_rapier.so} for the requested ABI. The
    * manifest lives at {@code /motiquies/sable/androidqa/sha256.properties};
    * files larger than {@link #MAX_LIBRARY_BYTES} are rejected before hashing.
    */
   static byte[] verifiedBinary(String abi) throws IOException {
      Properties hashes = new Properties();
      InputStream stream = resource(RESOURCE_ROOT + "sha256.properties");

      try {
         hashes.load(stream);
      } catch (Throwable failure) {
         if (stream != null) {
            try {
               stream.close();
            } catch (Throwable closeFailure) {
               failure.addSuppressed(closeFailure);
            }
         }

         throw failure;
      }

      if (stream != null) {
         stream.close();
      }

      stream = resource(RESOURCE_ROOT + abi + "/libsable_rapier.so");
      byte[] binary;

      try {
         // Read one extra byte so an oversized file is detected without
         // loading an unbounded resource into memory.
         byte[] candidate = stream.readNBytes(MAX_LIBRARY_BYTES + 1);
         if (candidate.length > MAX_LIBRARY_BYTES
               || !sha256(candidate).equals(hashes.getProperty(abi))) {
            throw new IOException("Embedded Sable Rapier failed SHA-256 verification for " + abi);
         }

         binary = candidate;
      } catch (Throwable failure) {
         if (stream != null) {
            try {
               stream.close();
            } catch (Throwable closeFailure) {
               failure.addSuppressed(closeFailure);
            }
         }

         throw failure;
      }

      if (stream != null) {
         stream.close();
      }

      return binary;
   }

   /**
    * Verifies and writes the native library to a private temporary file in the
    * launcher cache, returning its absolute path. The file is deleted on JVM
    * exit; the caller loads it with {@code System.load}.
    */
   public static Path prepare() {
      try {
         Path tmpDir = Path.of(System.getProperty("java.io.tmpdir")).toRealPath();
         if (!isPrivateCache(tmpDir.toString())) {
            throw new IOException("Sable Rapier requires the private Zalith cache directory");
         } else {
            byte[] binary = verifiedBinary(abi(System.getProperty("os.arch")));
            Path library = Files.createTempFile(tmpDir, "motiquies-sable-rapier-", ".so",
                  PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
            library.toFile().deleteOnExit();
            Files.write(library, binary, new OpenOption[0]);
            return library;
         }
      } catch (IOException failure) {
         throw new UncheckedIOException("Could not prepare Android Sable Rapier", failure);
      }
   }

   private static InputStream resource(String name) throws IOException {
      InputStream stream = NativeLibrary.class.getResourceAsStream(name);
      if (stream == null) {
         throw new IOException("Missing Sable Rapier resource " + name);
      } else {
         return stream;
      }
   }

   private static String sha256(byte[] data) {
      try {
         return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(data));
      } catch (NoSuchAlgorithmException failure) {
         throw new IllegalStateException("JVM SHA-256 support is missing", failure);
      }
   }

   static {
      PRIVATE_PATH = Pattern.compile(PRIVATE_ROOT);
      // The temp directory itself must be the app's cache directory (optional
      // trailing slash is accepted by the original pattern).
      PRIVATE_CACHE = Pattern.compile(PRIVATE_ROOT + "cache/?");
   }
}
