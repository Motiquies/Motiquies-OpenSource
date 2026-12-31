package org.motiquies.retry;

import java.io.IOException;
import java.nio.channels.FileChannel;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.*;
import java.util.regex.Pattern;
import static java.nio.file.LinkOption.NOFOLLOW_LINKS;
import static java.nio.file.StandardOpenOption.READ;

/** Only export known values. A pasted report never includes raw log lines or exception text. */
final class Evidence {
    static final String BRIDGE = "3.4.5", RELEASE = "3.5.0", PATCH = "3.5.1";
    private static final Pattern VERSION = Pattern.compile("[0-9]{1,4}\\.[0-9]{1,4}\\.[0-9]{1,4}(?:-RC[0-9]{1,4}[A-Z]?)?");
    private static final Set<String> STAGES = Set.of("ROLLBACK","STATE","RECOVERY","WORKER","INDEX",
        "PLAN","LOCAL","ENGINE","DOWNLOAD","VERIFY","INSTALL");
    private static final Set<String> CODES = Set.of("NO_CONFIRMATION","HOLD","ERROR","CUSTOM","TIMEOUT",
        "DNS","TLS","CONNECT","ACCESS","SIGNATURE","STORAGE","LOCAL_CONFLICT","CONTENT","DIGEST",
        "EXPIRED","SEQUENCE","CHANNEL","LIMITS","RECEIPT","UNSUPPORTED_RELEASE","ENGINE_DIGEST",
        "FEED_LENGTH","RECOVERY","ROLLBACK","ROUTES","UNKNOWN","WORKER","BUSY");
    static final int MAX_JOURNAL = 96 * 1024;
    static final String UNKNOWN = "?";

    record Fault(Instant time, String stage, String code, String source, String target) {
        boolean rollback() { return stage.equals("ROLLBACK"); }
        String wire() { return time+" "+stage+" "+code+" "+source+" "+target; }
        String tag() { return stage+"/"+code; }
    }

    static String version(String value) {
        return VERSION.matcher(value).matches() ? value : UNKNOWN;
    }
    static boolean validCode(String code) {
        return CODES.contains(code) || code.matches("HTTP_[1-5][0-9]{2}");
    }
    static String cleanCode(String code) { return validCode(code) ? code : "UNKNOWN"; }
    static boolean stage(String stage) { return STAGES.contains(stage); }

    static byte[] bytes(Path path, int cap) throws IOException {
        if (Files.notExists(path, NOFOLLOW_LINKS)) return new byte[0];
        if (!Files.isRegularFile(path, NOFOLLOW_LINKS) || Files.size(path)>cap) throw new IOException("METADATA");
        try (var in = Files.newInputStream(path, READ, NOFOLLOW_LINKS)) {
            byte[] data = in.readNBytes(cap+1);
            if (data.length>cap) throw new IOException("METADATA");
            return data;
        }
    }
    static String text(Path path, int cap) throws IOException {
        return new String(bytes(path, cap), StandardCharsets.UTF_8).strip();
    }
    static String versionAt(Path path) throws IOException { return version(text(path,128)); }
    static boolean enabled(Path root) {
        Path config = root.resolve("config");
        Path flag = config.resolve("motiquies-auto-update.txt");
        try {
            if (Files.notExists(config, NOFOLLOW_LINKS)) return true;
            return Files.isDirectory(config, NOFOLLOW_LINKS)
                && (Files.notExists(flag, NOFOLLOW_LINKS) || "on".equals(text(flag,31)));
        } catch (IOException | SecurityException e) { return false; }
    }
    static String tail(Path log) throws IOException {
        if (Files.notExists(log, NOFOLLOW_LINKS)) return "";
        if (!Files.isRegularFile(log, NOFOLLOW_LINKS)) throw new IOException("LOG");
        try (FileChannel ch = FileChannel.open(log, READ, NOFOLLOW_LINKS)) {
            long offset = Math.max(0, ch.size()-16384);
            ch.position(offset);
            var buffer = ByteBuffer.allocate(16384);
            while (buffer.hasRemaining() && ch.read(buffer)>0) { /* bounded */ }
            String rows = StandardCharsets.UTF_8.decode(buffer.flip()).toString();
            int start = offset>0 ? rows.indexOf('\n') : -1;
            return offset>0 && start<0 ? "" : rows.substring(start+1);
        }
    }
    static Instant date(String text) {
        try {
            if (text.length()<=35 && text.endsWith("Z")) return Instant.parse(text);
        } catch (DateTimeParseException ignored) {}
        return null;
    }
    /** Native failure.txt has six fields. Private pause proofs omit the exception class. */
    static Fault parse(String input, boolean proof) {
        String[] f = input.split(" ", -1);
        if (f.length!=(proof?5:6) || !stage(f[1]) || !validCode(f[2])
                || !version(f[3]).equals(f[3]) || !version(f[4]).equals(f[4])
                || !proof && !f[5].matches("[A-Za-z0-9_$]{1,100}")) return null;
        var at = date(f[0]);
        if (at==null || f[2].equals("BUSY")) return null;
        return new Fault(at,f[1],f[2],f[3],f[4]);
    }

    static final class Timeline {
        Instant restored, success;
        String confirmed = UNKNOWN, appliedTarget = UNKNOWN;
        Fault legacy;
        boolean newerSuccess(Fault f) {
            return success!=null && success.isAfter(f.time());
        }
    }

    /** A single route failure may be followed by a successful mirror with no update.
     * Historic unstructured errors only count in the JVM that wrote them. */
    static Timeline timeline(Path dir, String current, Instant start) throws IOException {
        Timeline t = new Timeline();
        int feeds=0;
        String pendingTarget=UNKNOWN;
        for (String line : tail(dir.resolve("events.log")).split("\\R")) {
            int space=line.indexOf(' ');
            if (space<1 || space>35 || line.length()>512) continue;
            Instant stamp=date(line.substring(0,space));
            if (stamp==null) continue;
            String msg=line.substring(space+1);
            if (msg.equals("restored")) {
                t.restored=stamp;
                t.appliedTarget=pendingTarget;
                t.legacy=null;
                continue;
            }
            if (msg.startsWith("confirmed ") || msg.endsWith("MQ1 applied") ||
                    msg.startsWith("verified prefetch ") || msg.startsWith("Motiquies bridge ") && msg.contains(" / READY / ")) {
                t.success=stamp;
                t.legacy=null;
                feeds=0;
                t.restored=null;
                t.confirmed=msg.startsWith("confirmed ")?version(msg.substring(10)):UNKNOWN;
                pendingTarget=UNKNOWN;
                if (msg.endsWith("MQ1 applied")) {
                    String[] words=msg.split(" ");
                    if (words.length==5 && words[1].equals("->")) pendingTarget=version(words[2]);
                }
                continue;
            }
            if (stamp.isBefore(start) || stamp.isAfter(Instant.now().plusSeconds(3))) continue;
            if (msg.matches("feed [a-zA-Z0-9_$]{1,100}")) {
                if (++feeds>=2) t.legacy=new Fault(stamp,"INDEX","ROUTES",current,UNKNOWN);
            } else if (msg.matches("unchanged [a-zA-Z0-9_$]{1,100}")) {
                t.legacy=new Fault(stamp,"INSTALL","UNKNOWN",current,UNKNOWN);
            }
        }
        return t;
    }
    private Evidence() {}
}
