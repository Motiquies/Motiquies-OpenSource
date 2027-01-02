package org.motiquies.retry;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.*;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import java.util.zip.ZipInputStream;
import java.io.ByteArrayInputStream;
import static java.nio.file.LinkOption.NOFOLLOW_LINKS;

/**
 * One explicitly scoped alternative to the fresh-install receipt. A previously installed
 * official bootstrap can survive a manual modpack upgrade. No uploaded or local file is
 * trusted as a source of accepted fingerprints.
 */
final class CompatibleBootstrap {
    static final String FILE = "mods/motiquies-updater.jar";
    private static final String MENU = "mods/motiquies-menus-0.2.11.jar";
    private static final String EMBEDDED = "motiquies-bootstrap/updater.jar";
    private static final String WORKER = "motiquies-bootstrap/worker.jar";
    private static final String MIGRATION = "org/motiquies/menus/UpdaterBootstrapMigration.class";
    private static final String FRESH = "@FRESH_SHA@";
    private static final int FRESH_SIZE = @FRESH_SIZE@;

    private static String sha(byte[] bytes) {
        try { return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes)); }
        catch (NoSuchAlgorithmException e) { throw new AssertionError(e); }
    }

    private static String expected(long bytes) {
        if (bytes == @SIZE_351@) return "@SHA_351@";
        if (bytes == @SIZE_350@) return "@SHA_350@";
        return null;
    }

    private static byte[] read(ZipFile jar, String name, int max) throws IOException {
        ZipEntry entry = jar.getEntry(name);
        if (entry == null || entry.getSize() <= 0 || entry.getSize() > max)
            throw new IOException("Invalid handoff resource");
        try (InputStream in = jar.getInputStream(entry)) {
            byte[] bytes = in.readNBytes(max + 1);
            if (entry.getSize() != bytes.length) throw new IOException("Truncated handoff resource");
            return bytes;
        }
    }

    private static boolean existingMatches(Path saved, long size, String hash) throws IOException {
        if (Files.notExists(saved, NOFOLLOW_LINKS)) return true;
        if (!Files.isRegularFile(saved, NOFOLLOW_LINKS) || Files.size(saved) != size) return false;
        try (InputStream in = Files.newInputStream(saved, NOFOLLOW_LINKS)) {
            return hash.equals(sha(in.readNBytes((int) size + 1)));
        }
    }

    /** The menu itself is also SHA-256 verified by the 314-file pass. Both copies must agree. */
    static String alternative(Path root, long bytes, long freshSize, String freshDigest) throws IOException {
        String accepted = expected(bytes);
        if (accepted == null || freshSize != FRESH_SIZE || !FRESH.equals(freshDigest)) return null;
        Path menu = root.resolve(MENU);
        if (!Files.isRegularFile(menu, NOFOLLOW_LINKS) || Files.size(menu) > 4_194_304) return null;
        Path state = root.resolve(".motiquies-update");
        if (!existingMatches(state.resolve("updater-before-" + accepted + ".jar.bak"), bytes, accepted))
            return null;
        try (ZipFile jar = new ZipFile(menu.toFile())) {
            byte[] target = read(jar, EMBEDDED, 262144);
            if (target.length != freshSize || !FRESH.equals(sha(target))) return null;
            byte[] worker = read(jar, WORKER, 524288);
            byte[] migration = read(jar, MIGRATION, 262144);
            if (!existingMatches(state.resolve("bootstrap-migration-worker-352.jar"), worker.length, sha(worker)))
                return null;
            boolean bootSeen = false, classSeen = false;
            try (var zip = new ZipInputStream(new ByteArrayInputStream(worker))) {
                for (ZipEntry entry; (entry = zip.getNextEntry()) != null; ) {
                    if (entry.getName().equals(EMBEDDED) && !bootSeen) {
                        bootSeen = MessageDigest.isEqual(target, zip.readNBytes(target.length + 1));
                        if (!bootSeen) return null;
                    } else if (entry.getName().equals(MIGRATION) && !classSeen) {
                        classSeen = MessageDigest.isEqual(migration, zip.readNBytes(migration.length + 1));
                        if (!classSeen) return null;
                    } else return null;
                }
            }
            return bootSeen && classSeen ? accepted : null;
        }
    }

    private CompatibleBootstrap() {}
}
