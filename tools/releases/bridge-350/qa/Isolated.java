package qa;

import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.util.*;

/** Deterministic offline test origin. Classpath of the standalone QA harness only. */
public final class Isolated {
    static Path source;
    static String mode;
    public static void change(String v){ mode=v; }
    public static void setup(String path, String scenario) {
        if (scenario.equals("live")) return;
        mode = scenario;
        source = Path.of(path);
        URL.setURLStreamHandlerFactory(protocol -> protocol.equals("https") ? new URLStreamHandler() {
            @Override protected URLConnection openConnection(URL url) { return new Reply(url); }
        } : null);
    }

    static final class Reply extends HttpURLConnection {
        byte[] data;
        String range;
        Reply(URL url) { super(url); }
        public void connect() throws IOException {
            if (data!=null) return;
            String name = url.getPath().substring(url.getPath().lastIndexOf('/')+1).replace("%2B","+");
            boolean author = name.startsWith("kaleidoscopedoll-");
            if (mode.equals("offline")) throw new IOException("forced offline");
            if (mode.equals("nonet")) throw new AssertionError("unexpected network request");
            if (mode.equals("timeout")) throw new SocketTimeoutException();
            if (mode.equals("stopdoll") && author) throw new SocketTimeoutException();
            if (mode.equals("mirror") && url.getHost().equals("mc.yzstu.top") && !name.endsWith(".txt")) {
                responseCode=522; data=new byte[0];return;
            }
            if (mode.equals("stopdoll") && !author) System.out.println("QA got "+name.substring(0,12));
            if (!name.matches("[+a-zA-Z0-9._-]+")) throw new IOException("unexpected path");
            var input=source.resolve(name);
            if (!Files.isRegularFile(input)) throw new IOException("not in QA feed");
            String wanted = getRequestProperty("Range");
            if (wanted==null) {
                responseCode=200;data=Files.readAllBytes(input);
                if (mode.equals("invalid") && name.endsWith(".txt")) data[1]^=2;
                if (mode.equals("badengine") && name.endsWith(".bin")) data[0]^=2;
                if (mode.equals("corrupt") && author) data[0]^=5;
            } else {
                var r=wanted.substring(6).split("-");
                int from=Integer.parseInt(r[0]),to=Integer.parseInt(r[1]);
                try (var f=new RandomAccessFile(input.toFile(),"r")) {
                    data=new byte[to-from+1];
                    f.seek(from);f.readFully(data);
                    range="bytes "+from+"-"+to+"/"+f.length();
                    if(mode.equals("badrange"))range="bytes 0-0/1";
                }
                responseCode=206;
            }
            if (mode.equals("slow")) {
                try { Thread.sleep(350); } catch(InterruptedException e) { throw new InterruptedIOException(); }
            }
        }
        public int getResponseCode() throws IOException { connect(); return responseCode; }
        public long getContentLengthLong() { return data.length; }
        public String getHeaderField(String name) { return name.equalsIgnoreCase("Content-Range")?range:null; }
        public InputStream getInputStream() throws IOException { connect(); return new ByteArrayInputStream(data); }
        public void disconnect() {}
        public boolean usingProxy(){return false;}
    }
}
