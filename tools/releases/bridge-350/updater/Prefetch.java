package org.motiquies.update;

import java.io.IOException;
import java.nio.file.*;
import java.nio.channels.FileChannel;
import java.util.*;
import java.util.function.Consumer;
import static java.nio.file.LinkOption.NOFOLLOW_LINKS;
import static org.motiquies.update.Boot.*;

/**
 * A menu can prepare this one signed hop while the game is open.
 * No transaction files, live mods or user settings are written by the download.
 * The next bootstrap validates the plan, local files and each cached payload again.
 */
public final class Prefetch {
    static final String SOURCE = "3.4.5";
    static final String TARGET = "3.5.0";
    private static final String PLAN = "complete.index";
    private static final String CACHE = "forward-" + TARGET;

    private Prefetch() {}

    static Path dir(Path d) throws IOException {
        Path cache = d.resolve(CACHE);
        require(!Files.isSymbolicLink(d) && !Files.isSymbolicLink(cache), "linked cache");
        return cache;
    }

    private static byte[] readLimited(Path p, int cap) throws IOException {
        if (!Files.isRegularFile(p, NOFOLLOW_LINKS) || Files.size(p) > cap) return null;
        try (var in = Files.newInputStream(p, NOFOLLOW_LINKS)) {
            byte[] data = in.readNBytes(cap + 1);
            return data.length > cap ? null : data;
        }
    }

    static byte[] cached(Path d, String digest, int cap) throws Exception {
        require(digest.matches("[0-9a-f]{64}"), "cache key");
        byte[] b = readLimited(dir(d).resolve(digest), cap);
        return b != null && hash(b).equals(digest) ? b : null;
    }

    static String[] prepared(Path d, String source) {
        if (!SOURCE.equals(source)) return null;
        try {
            Path plan = dir(d).resolve(PLAN);
            byte[] data = readLimited(plan, 250000);
            if (data == null) return null;
            long age = System.currentTimeMillis() - Files.getLastModifiedTime(plan, NOFOLLOW_LINKS).toMillis();
            if (age < 0 || age > 86400000L) return null;
            String[] lines = verify(data, source);
            if (lines.length > 1 && TARGET.equals(lines[0].split("\t")[2])) return lines;
        } catch (Exception e) {
            log(d, "discard prefetch index " + reason(e));
        }
        return null;
    }

    // Only retire content-addressed files in the successfully applied, signed plan.
    static void retire(Path d, String[] lines) {
        try {
            Path cache = dir(d);
            Files.deleteIfExists(cache.resolve(PLAN));
            for (String line : lines) {
                String[] r = line.split("\t");
                if (r.length != 7) continue;
                String sha = r[0].equals("MQ1") ? r[6] : r[2];
                if (sha.matches("[0-9a-f]{64}")) Files.deleteIfExists(cache.resolve(sha));
            }
            Files.deleteIfExists(cache);
        } catch (IOException ignored) {}
    }

    static byte[] engine(Path d, String sha, boolean reuse) throws Exception {
        byte[] warm = reuse ? cached(d, sha, 128000) : null;
        if (warm != null) return warm;
        Exception last = null;
        int route = 0;
        for (String site : Fetch.sites) {
            route++;
            try {
                byte[] data = download(site, "Motiquies-engine-" + sha + ".bin", 128000);
                require(hash(data).equals(sha), "engine digest");
                return data;
            } catch (IOException ex) {
                log(d, "engine " + route + " " + reason(ex));
                last = ex;
            }
        }
        throw last;
    }

    private static boolean ready(Path d) throws Exception {
        Path p = d.resolve("pending");
        String current = read(d.resolve("current"));
        if (Files.notExists(p, NOFOLLOW_LINKS)) return SOURCE.equals(current);
        return ("3.4.3".equals(current) || "3.4.4".equals(current) || SOURCE.equals(current))
            && SOURCE.equals(read(p)) && Files.isRegularFile(d.resolve("committed"), NOFOLLOW_LINKS)
            && SOURCE.equals(read(d.resolve("healthy")));
    }

    /** Called on a background thread by the signed bridge. The sink receives only non-sensitive status. */
    public static void prepare(Path game, Consumer<String> sink) throws Exception {
        Path root = game.toRealPath();
        Path d = root.resolve(".motiquies-update");
        require(Files.isDirectory(d, NOFOLLOW_LINKS), "unsafe metadata");
        String phase = "LOCAL";
        try (var channel = FileChannel.open(d.resolve("lock"), StandardOpenOption.CREATE,
                    StandardOpenOption.WRITE, NOFOLLOW_LINKS); var lock = channel.tryLock()) {
            require(lock != null, "busy");
            if (!UpdatePreference.enabled(root) || !Files.notExists(d.resolve("hold"), NOFOLLOW_LINKS)) {
                sink.accept("PAUSED"); return;
            }
            require(ready(d), "receipt");
            Path cache = dir(d);
            Files.createDirectories(cache);
            phase = "INDEX";
            sink.accept(phase);
            byte[] data = null;
            String[] lines = null;
            Exception last = null;
            int route = 0;
            for (String site : Fetch.sites) {
                route++;
                try {
                    data = download(site, "Motiquies-" + SOURCE + "-update.txt", 250000);
                    String[] candidate = verify(data, SOURCE);
                    require(candidate.length > 1 && TARGET.equals(candidate[0].split("\t")[2]), "channel");
                    lines = candidate;
                    break;
                } catch (Exception ex) {
                    last = ex;
                    log(d, "prefetch index " + route + " " + reason(ex));
                }
            }
            if (lines == null) throw last;
            String sha = lines[0].split("\t")[6];
            var rows = new ArrayList<String[]>();
            long raw = 0;
            for (int i = 1; i < lines.length; ++i) {
                String[] r = lines[i].split("\t");
                if (r[0].equals("base") || r[0].equals("id")) continue;
                require(r.length == 7 && !r[0].equalsIgnoreCase("mods/motiquies-updater.jar")
                    && r[2].matches("-|[a-f0-9]{64}"), "file");
                long bytes = Long.parseLong(r[5]);
                require(bytes >= 0 && bytes <= 67108864, "file length");
                raw += bytes;
                rows.add(r);
            }
            require(raw <= 180000000 && rows.size() <= 128 && !rows.isEmpty(), "limits");
            phase = "LOCAL";
            require(Files.getFileStore(d).getUsableSpace() > raw * 3 + 16 * 1024 * 1024, "storage");
            phase = "ENGINE";
            sink.accept(phase);
            write(cache.resolve(sha), engine(d, sha, true));
            phase = "DOWNLOAD";
            Fetch.transfer(root, rows, TARGET, sink);
            phase = "VERIFY";
            sink.accept(phase);
            require(ready(d) && Files.notExists(d.resolve("hold"), NOFOLLOW_LINKS)
                    && UpdatePreference.enabled(root), "paused");
            write(cache.resolve(PLAN), data);
            clear(d);
            log(d, "verified prefetch " + SOURCE + " -> " + TARGET);
            sink.accept("READY");
        } catch (Exception e) {
            if (!UpdatePreference.enabled(root) || Thread.currentThread().isInterrupted()) {
                sink.accept("PAUSED"); return;
            }
            failed(d, phase, SOURCE, TARGET, e);
            sink.accept("ERROR " + phase + " " + reason(e));
        }
    }
}
