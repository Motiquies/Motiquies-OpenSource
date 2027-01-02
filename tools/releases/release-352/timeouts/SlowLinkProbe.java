package org.motiquies.update;

import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.security.cert.Certificate;
import java.util.*;
import java.util.zip.*;
import javax.net.ssl.HttpsURLConnection;

/** Feed real inputs through synthetic deadlines. No wall-clock waits and no socket connections. */
public final class SlowLinkProbe {
    private static final String SITE = "mc.yzstu.top";
    private static final String SECOND = "motiquies.yuchan.moe";
    private static final String DOLL = "kaleidoscopedoll-1.4.2-neoforge+mc1.21.1.jar";
    private static final String SIGNED = "Motiquies-3.5.1-update.txt";
    private static final String ENGINE = "Motiquies-engine-f13281c5853b42a5c8666f879b18672959384051d6ce1e813704629c5350b6e8.bin";
    private static final List<String> visits = new ArrayList<>();
    private static byte[] blob, compressed, expected;
    private static String resource, mode;
    private static boolean isRange, isAuthor;
    private static int run;
    private static void require(boolean valid, String name) {
        if (!valid) throw new AssertionError(name + ": " + mode + " " + visits);
    }

    private static final class Reply extends HttpsURLConnection {
        Reply(URL url) { super(url); }
        @Override public void connect() { throw new AssertionError("network prohibited"); }
        @Override public void disconnect() {}
        @Override public String getCipherSuite() { throw new AssertionError(); }
        @Override public Certificate[] getLocalCertificates() { throw new AssertionError(); }
        @Override public Certificate[] getServerCertificates() { throw new AssertionError(); }
        @Override public boolean usingProxy() { return false; }
        @Override public int getResponseCode() throws IOException {
            String leaf = url.getPath().substring(url.getPath().lastIndexOf('/') + 1).replace("%2B", "+");
            require(leaf.equals(resource) && !getInstanceFollowRedirects() && !getUseCaches(), "source/redirect");
            String host = isAuthor
                    ? (visits.isEmpty() ? "mediafilez.forgecdn.net" : "cdn.modrinth.com")
                    : (visits.isEmpty() ? SITE : SECOND);
            require(host.equals(url.getHost()) && visits.size() < 2, "origin or count");
            String range = isRange ? "bytes=0-" + (blob.length - 1) : null;
            require(Objects.equals(getRequestProperty("Range"), range), "request range");
            visits.add(host);
            int connect = switch (mode) {
                case "connect6" -> 6000;
                case "connect9" -> 9000;
                case "first" -> visits.size() == 1 ? 20000 : 0;
                default -> 0;
            };
            int read = switch (mode) {
                case "read10" -> 10000;
                case "read16" -> 16000;
                default -> 0;
            };
            if (connect > getConnectTimeout() || read > getReadTimeout())
                throw new SocketTimeoutException("synthetic deadline");
            return isRange ? HTTP_PARTIAL : HTTP_OK;
        }
        @Override public long getContentLengthLong() { return blob.length; }
        @Override public InputStream getInputStream() { return new ByteArrayInputStream(blob); }
        @Override public String getHeaderField(String key) {
            require(isRange && "Content-Range".equals(key), "response range");
            return "bytes 0-" + (blob.length - 1) + "/" + blob.length;
        }
    }
    private static boolean expectedSuccess(boolean modern) {
        return switch (mode) {
            case "first" -> true;
            case "connect6" -> modern;
            case "read10" -> modern || isAuthor; // Old loaders already allowed 15 s for this origin.
            case "connect9", "read16" -> false;
            default -> throw new AssertionError("unknown test");
        };
    }
    private static void test(String operation, boolean modern) throws Exception {
        visits.clear();
        Path root = Path.of("delay-" + (++run)).toAbsolutePath();
        Path d = Files.createDirectories(root.resolve(".motiquies-update"));
        Files.writeString(d.resolve("current"), "3.5.1\n");
        isRange = operation.equals("range");
        isAuthor = operation.equals("author");
        boolean ok = expectedSuccess(modern);
        if (operation.equals("feed")) {
            resource = SIGNED;
            blob = Files.readAllBytes(Path.of(SIGNED));
            Boot.run(root);
            boolean failure = Files.exists(d.resolve("failure.txt"));
            require(failure != ok && (!failure || Files.readString(d.resolve("failure.txt")).contains("INDEX TIMEOUT")),
                    "real signed no-update envelope result");
            require(Files.notExists(d.resolve("hold")) && Files.notExists(d.resolve("pending")), "false pause");
        } else if (operation.equals("engine")) {
            resource = ENGINE;
            blob = Files.readAllBytes(Path.of(ENGINE));
            try {
                byte[] data = Prefetch.engine(d, Boot.hash(blob), false);
                require(ok && Arrays.equals(blob, data), "unexpected engine");
            } catch (SocketTimeoutException failure) { require(!ok, "engine timeout"); }
        } else {
            resource = isAuthor ? DOLL : "Motiquies-3.5.2-CurseForge.zip";
            blob = isAuthor ? Files.readAllBytes(Path.of(DOLL)) : compressed;
            byte[] data = isAuthor ? blob : expected;
            String path = "mods/" + (isAuthor ? DOLL : "range.jar");
            var row = new String[] {path, "-", Boot.hash(data), "0", ""+blob.length, ""+data.length, ""+blob.length};
            try {
                Fetch.stage(root, Collections.singletonList(row), "3.5.2");
                require(ok, "unexpected success");
            } catch (SocketTimeoutException failure) { require(!ok, "file timeout"); }
            Path staged = d.resolve("stage").resolve(path);
            require(ok ? Arrays.equals(data, Files.readAllBytes(staged)) : Files.notExists(staged),
                    "incomplete data committed");
        }
        require(visits.size() == (ok && !mode.equals("first") ? 1 : 2), "retry count " + operation);
    }
    private static void testRemaining(boolean modern) throws Exception {
        var remaining = Fetch.class.getDeclaredMethod("remaining",long.class);
        require(remaining.trySetAccessible(), "remaining inaccessible");
        require((int)remaining.invoke(null, System.nanoTime()+30_000_000_000L) == (modern ? 15000 : 4000),
                "cap");
        int value = (int)remaining.invoke(null, System.nanoTime()+1_000_000_000L);
        require(value > 0 && value <= 1000, "remaining budget ignored");
        try {
            remaining.invoke(null, System.nanoTime()-1);
            throw new AssertionError("expired budget accepted");
        } catch (java.lang.reflect.InvocationTargetException e) {
            require(e.getCause() instanceof InterruptedIOException
                    && "TIMEOUT".equals(Boot.reason((Exception)e.getCause())), "wrong timeout");
        }
    }
    @SuppressWarnings("removal")
    public static void main(String[] args) throws Exception {
        require(System.getSecurityManager() != null
                && "localqa.LocalOnly".equals(System.getSecurityManager().getClass().getName())
                && Files.readString(Path.of(".timeout-qa")).equals("offline only"), "missing guard");
        URL.setURLStreamHandlerFactory(protocol -> "https".equals(protocol) ? new URLStreamHandler() {
            @Override protected URLConnection openConnection(URL url) { return new Reply(url); }
        } : null);
        boolean modern = args[0].equals("3.5.2");
        expected = Files.readAllBytes(Path.of("updater.jar")); // A real JAR for an opaque DEFLATE range.
        Deflater z = new Deflater(6, true);
        try (var bytes = new ByteArrayOutputStream()) {
            try (var stream = new DeflaterOutputStream(bytes, z)) { stream.write(expected); }
            compressed = bytes.toByteArray();
        } finally { z.end(); }
        for (String operation : List.of("feed", "engine", "range", "author")) {
            for (String choice : List.of("first", "connect6", "connect9", "read10", "read16")) {
                mode = choice;
                test(operation, modern);
            }
        }
        testRemaining(modern);
        System.out.println("CHECK simulated delay " + run + " requests plus remaining-budget tests");
    }
}
