package org.motiquies.update;

import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.security.cert.Certificate;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.Consumer;
import java.util.zip.*;
import javax.net.ssl.HttpsURLConnection;
import static java.nio.charset.StandardCharsets.UTF_8;

/** Regression fixture only. Every HTTPS connection ends in this local handler. No signed index is invented. */
public final class TimeoutProbe {
    private static final List<String> calls = new CopyOnWriteArrayList<>();
    private static final List<String> sites = List.of("mc.yzstu.top", "motiquies.yuchan.moe");
    private static final byte[] PLAIN = "offline timeout fixture\n".getBytes(UTF_8);
    private static byte[] compressed;
    private static boolean recoverFile, modern;

    private static void check(boolean ok, String label) {
        if (!ok) throw new AssertionError(label + ": " + calls);
    }

    private static final class Stub extends HttpsURLConnection {
        Stub(URL url) { super(url); }
        public boolean usingProxy() { return false; }
        public void connect() { throw new AssertionError("Unexpected connect"); }
        public void disconnect() {}
        public String getCipherSuite() { throw new AssertionError(); }
        public Certificate[] getLocalCertificates() { throw new AssertionError(); }
        public Certificate[] getServerCertificates() { throw new AssertionError(); }
        public int getResponseCode() throws IOException {
            calls.add(url.getHost()+" "+getConnectTimeout()+"/"+getReadTimeout()+" "+url.getPath());
            if (recoverFile && calls.size() == 2) return 206;
            throw new SocketTimeoutException("synthetic timeout");
        }
        public String getHeaderField(String key) {
            check("Content-Range".equals(key), "unexpected header");
            return "bytes 0-" + (compressed.length-1) + "/" + compressed.length;
        }
        public InputStream getInputStream() {
            check(recoverFile && calls.size() == 2, "unexpected body");
            return new ByteArrayInputStream(compressed);
        }
    }

    private static Path setup(String folder, String version) throws IOException {
        Path root = Path.of(folder).toAbsolutePath();
        Path dir = Files.createDirectories(root.resolve(".motiquies-update"));
        Files.writeString(dir.resolve("current"), version+"\n", StandardOpenOption.CREATE_NEW);
        return root;
    }

    private static void inspect(String phase, int connect, int read, String path, List<String> hosts) {
        check(calls.size() == hosts.size(), phase+" attempt count");
        for (int i = 0; i < hosts.size(); i++) {
            check(calls.get(i).equals(hosts.get(i)+" "+connect+"/"+read+" "+path), phase+" URL or timeout");
        }
        System.out.println("CHECK " + phase + " " + calls.size() + " " + connect + "/" + read + " ms");
        calls.clear();
    }

    private static void file(String version) throws Exception {
        var deflate = new Deflater(6, true);
        try (var bytes = new ByteArrayOutputStream()) {
            try (var stream = new DeflaterOutputStream(bytes, deflate)) { stream.write(PLAIN); }
            compressed = bytes.toByteArray();
        } finally { deflate.end(); }
        Path root = setup("file", version);
        String digest = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(PLAIN));
        var row = new String[] {"mods/sample.bin", "-", digest, "0", ""+compressed.length,
                ""+PLAIN.length, ""+compressed.length};
        recoverFile = true;
        Fetch.stage(root, Collections.singletonList(row), version);
        recoverFile = false;
        inspect("file-fallback", modern ? 8000 : 4000, modern ? 15000 : 4000, "/downloads/Motiquies-"+version+"-CurseForge.zip", sites);
        check(Arrays.equals(PLAIN,Files.readAllBytes(root.resolve(".motiquies-update/stage/mods/sample.bin"))),
                "local sample not staged");

        String filename = "kaleidoscopedoll-1.4.2-neoforge+mc1.21.1.jar";
        var author = new String[] {"mods/"+filename, "-",
            "f802743a879892b7d62210e43a1f25f46e7f4f94852ff1b531d8affb23da2951", "0",
            "3744886","3744886","3744886"};
        try { Fetch.stage(root, Collections.singletonList(author), version); throw new AssertionError(); }
        catch (IOException expected) { }
        String waits = (modern ? "8000" : "4000") + "/15000";
        check(calls.size()==2 && calls.get(0).startsWith("mediafilez.forgecdn.net " + waits + " ")
                && calls.get(1).startsWith("cdn.modrinth.com " + waits + " "), "author retries");
        System.out.println("CHECK author-exception 2 " + waits + " ms");
        calls.clear();
    }

    private static void bridge(String version, int connect, int read) throws Exception {
        var api = Class.forName("org.motiquies.update.Prefetch");
        var engine = api.getDeclaredMethod("engine", Path.class, String.class, boolean.class);
        String key = "0".repeat(64);
        try { engine.invoke(null, setup("engine", version).resolve(".motiquies-update"), key, false); throw new AssertionError(); }
        catch (java.lang.reflect.InvocationTargetException e) {
            check(e.getCause() instanceof SocketTimeoutException, "engine exception");
        }
        inspect("engine", connect, read, "/downloads/Motiquies-engine-"+key+".bin", sites);
        var prepare = api.getMethod("prepare", Path.class, Consumer.class);
        var states = new ArrayList<String>();
        Consumer<String> sink = states::add;
        prepare.invoke(null, setup("not-bridge", version), sink);
        check(calls.isEmpty() && states.getLast().startsWith("ERROR LOCAL"), "unexpected ordinary prefetch");
        states.clear();
        prepare.invoke(null, setup("bridge", "3.4.5"), sink);
        check(states.getLast().equals("ERROR INDEX TIMEOUT"), "bridge timeout");
        inspect("bridge-index", connect, read, "/downloads/Motiquies-3.4.5-update.txt", sites);
    }

    @SuppressWarnings("removal")
    public static void main(String[] args) throws Exception {
        check(System.getSecurityManager() != null && System.getSecurityManager().getClass().getName().equals("localqa.LocalOnly")
                && Files.readString(Path.of(".timeout-qa")).equals("offline only"), "missing guards");
        URL.setURLStreamHandlerFactory(protocol -> "https".equals(protocol) ? new URLStreamHandler() {
            protected URLConnection openConnection(URL url) { return new Stub(url); }
        } : null);
        String version = args[0];
        boolean old = version.equals("3.5.0");
        modern = version.equals("3.5.2");
        int connect = old ? 1800 : modern ? 8000 : 3500;
        int read = old ? 2400 : modern ? 15000 : 5000;
        var root = setup("feed", version);
        Boot.run(root);
        inspect("index", connect, read, "/downloads/Motiquies-"+version+"-update.txt", sites);
        String events = Files.readString(root.resolve(".motiquies-update/events.log"));
        check(events.contains("feed 1 TIMEOUT SocketTimeoutException")
                && events.contains("feed 2 TIMEOUT SocketTimeoutException"), "index logs");
        check(Files.readString(root.resolve(".motiquies-update/failure.txt")).contains(" INDEX TIMEOUT "),
                "both routes must fail before global failure");
        if (!old) bridge(version, connect, read);
        file(version);
        var method = Class.forName("org.motiquies.menus.PackUpdate").getDeclaredMethod("check", boolean.class);
        check(method.trySetAccessible(), "menu accessibility");
        for(int i=0;i<2;i++) {
            var result = (CompletableFuture<?>)method.invoke(null, false);
            check("".equals(result.get(10, TimeUnit.SECONDS)), "menu failure");
        }
        inspect("notification-cached-twice", 3000, 3000, "/server-download.html", List.of(sites.get(1)));
    }
}
