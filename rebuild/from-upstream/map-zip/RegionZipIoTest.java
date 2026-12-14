// SPDX-License-Identifier: GPL-3.0-only
import com.mapsyncer.util.HashUtils;
import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordingFile;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.Duration;
import java.util.Arrays;
import java.util.Random;
import java.util.concurrent.ForkJoinPool;
import java.util.stream.IntStream;
import java.util.zip.CRC32;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import java.util.zip.ZipOutputStream;

public final class RegionZipIoTest {
    private static final byte[] LOCAL_HEADER = {0x50, 0x4b, 0x03, 0x04};
    private static final byte[] END_HEADER = {0x50, 0x4b, 0x05, 0x06};
    private static final int REGIONS = 700;
    private static final int THREADS = 10;

    private static byte[] makeZip(int size, int commentLength) throws IOException {
        byte[] data = new byte[size];
        CRC32 crc = new CRC32();
        crc.update(data);
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (ZipOutputStream zip = new ZipOutputStream(bytes)) {
            ZipEntry entry = new ZipEntry("region.dat");
            entry.setMethod(ZipEntry.STORED);
            entry.setSize(data.length);
            entry.setCrc(crc.getValue());
            zip.putNextEntry(entry);
            zip.write(data);
            zip.closeEntry();
            zip.setComment("x".repeat(commentLength));
        }
        return bytes.toByteArray();
    }

    private static void check(boolean condition, String name) {
        if (!condition) throw new AssertionError(name);
    }

    private static void verify(Path path, byte[] bytes, boolean expected, String name) throws IOException {
        Files.write(path, bytes);
        check(HashUtils.isValidRegionZip(bytes) == expected, name + " byte[] reference");
        check(HashUtils.isValidRegionZip(path) == expected, name + " Path validator");
    }

    private static void testInputs(Path root) throws IOException {
        Path file = root.resolve("changes.zip");
        check(!HashUtils.isValidRegionZip((Path) null), "null path");
        check(!HashUtils.isValidRegionZip(file), "missing path");
        check(!HashUtils.isValidRegionZip(root), "directory cannot be read as a ZIP");
        byte[] zip = makeZip(36_000, 0);
        verify(file, zip, true, "ordinary ZIP");
        verify(file, makeZip(36_000, 65_535), true, "maximum standard ZIP comment");
        verify(file, Arrays.copyOf(zip, zip.length - 1), false, "truncated final byte");
        verify(file, Arrays.copyOf(zip, 21), false, "shorter than central-directory end header");
        byte[] updated = zip.clone();
        updated[100] ^= 1;
        verify(file, updated, true, "same-length payload modification");
        updated[0] = 0;
        verify(file, updated, false, "same-length replacement with invalid head");

        byte[] legacy = new byte[100_000];
        System.arraycopy(LOCAL_HEADER, 0, legacy, 0, 4);
        int boundary = legacy.length - 22 + 3 - 16 * 1024;
        for (int offset : new int[]{4, boundary - 3, boundary - 2, boundary - 1, boundary,
                legacy.length - 22, legacy.length - 21, legacy.length - 4}) {
            System.arraycopy(END_HEADER, 0, legacy, offset, 4);
            verify(file, legacy, offset <= legacy.length - 22, "legacy end marker at " + offset);
            Arrays.fill(legacy, offset, offset + 4, (byte) 0);
        }

        Random random = new Random(640);
        for (int i = 0; i < 128; i++) {
            byte[] data = new byte[random.nextInt(55_000) + 4];
            random.nextBytes(data);
            if (i % 3 != 0) System.arraycopy(LOCAL_HEADER, 0, data, 0, 4);
            if ((i & 1) == 0) System.arraycopy(END_HEADER, 0, data, random.nextInt(data.length - 3), 4);
            verify(file, data, HashUtils.isValidRegionZip(data), "seeded parity input " + i);
        }
        Files.delete(file);
        check(!HashUtils.isValidRegionZip(file), "removed file");
        System.out.println("ZIP compatibility checks passed");
    }

    private static void scan(Path[] entries, ForkJoinPool pool) throws Exception {
        long count = pool.submit(() -> IntStream.range(0, entries.length).parallel()
                .filter(i -> HashUtils.isValidRegionZip(entries[i])).count()).get();
        check(count == REGIONS, "700 accepted region ZIPs");
    }

    private static void compareReads(Path root, long limit) throws Exception {
        Path directory = Files.createDirectory(root.resolve("regions"));
        byte[][] masters = new byte[7][];
        for (int i = 0; i < masters.length; i++) {
            masters[i] = makeZip(48 * 1024 + i * 48 * 1024, 0);
        }
        Path[] entries = new Path[REGIONS];
        long logical = 0;
        for (int i = 0; i < entries.length; i++) {
            byte[] master = masters[i % masters.length];
            entries[i] = directory.resolve(i + ".zip");
            try (var channel = Files.newByteChannel(entries[i], StandardOpenOption.CREATE_NEW,
                    StandardOpenOption.WRITE, StandardOpenOption.SPARSE)) {
                ByteBuffer head = ByteBuffer.wrap(master, 0, 64);
                while (head.hasRemaining()) channel.write(head);
                channel.position(master.length - 128);
                ByteBuffer tail = ByteBuffer.wrap(master, master.length - 128, 128);
                while (tail.hasRemaining()) channel.write(tail);
            }
            logical += master.length;
        }
        for (int i = 0; i < masters.length; i++) {
            try (ZipFile fixture = new ZipFile(entries[i].toFile())) {
                try (var region = fixture.getInputStream(fixture.getEntry("region.dat"))) {
                    check(region.readAllBytes().length == 48 * 1024 * (i + 1), "valid sparse ZIP fixture");
                }
            }
        }

        Path jfr = root.resolve("scan.jfr");
        ForkJoinPool pool = new ForkJoinPool(THREADS);
        long elapsed;
        try (Recording recording = new Recording()) {
            scan(entries, pool);
            recording.enable("jdk.FileRead").withThreshold(Duration.ZERO).withoutStackTrace();
            recording.start();
            long start = System.nanoTime();
            scan(entries, pool);
            elapsed = System.nanoTime() - start;
            recording.stop();
            recording.dump(jfr);
        } finally {
            pool.shutdown();
        }
        long bytes = 0;
        int reads = 0;
        try (RecordingFile events = new RecordingFile(jfr)) {
            while (events.hasMoreEvents()) {
                var event = events.readEvent();
                String name = event.getString("path");
                if (name != null && Path.of(name).toAbsolutePath().startsWith(directory)) {
                    bytes += event.getLong("bytesRead");
                    reads++;
                }
            }
        }
        Files.delete(jfr);
        for (Path entry : entries) Files.delete(entry);
        Files.delete(directory);
        check(reads > 0 && bytes >= 4L * REGIONS, "JFR captured ZIP reads");
        System.out.printf("regions=%d threads=%d logicalBytes=%d bytesRead=%d readCalls=%d elapsedMs=%.3f%n",
                REGIONS, THREADS, logical, bytes, reads, elapsed / 1e6);
        check(bytes <= limit, "region bytes read exceeded limit " + limit);
    }

    public static void main(String[] args) throws Exception {
        Path root = Files.createDirectory(Path.of(args[0])).toAbsolutePath();
        testInputs(root);
        compareReads(root, Long.parseLong(args[1]));
    }
}
