package org.motiquies.menus;

import java.io.IOException;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.util.Map;
import java.util.function.Function;

/** Confirms only the currently running pack. A later line may carry rollback information. */
final class UpdateConfirmation {
    private UpdateConfirmation() {}
    private static final Map<String,String> CORE=Map.ofEntries(
        Map.entry("motiquies_menus","0.2.11"),
        Map.entry("motiquies_frame_pacing","0.1.5"),
        Map.entry("motiquies_client_migration","0.3.27"),
        Map.entry("motiquies_meter","0.2.0"),
        Map.entry("motiquies_mobile_lite","0.3.0"),
        Map.entry("motiquies_dnd","0.1.1"),
        Map.entry("motiquies_dnd_zh","1.0.0"),
        Map.entry("createfactorycontroller","1.2.4-neoforge-1.21.1"),
        Map.entry("dndesires","2.3a-BETA"),
        Map.entry("immersive_paintings","0.7.15"),
        Map.entry("karintea","1.0.0"),
        Map.entry("gammazone","1.2.0"),
        Map.entry("creategearsandtavern","1.2.0"),
        Map.entry("kaleidoscope_cookery_scarecrow_compat","1.0.1+neoforge.1.21.1-mqs350"),
        Map.entry("kaleidoscope_nether_equivalence","1.1.9-equivalence.4+mc1.21.1"),
        Map.entry("kaleidoscope_cookery","1.8.0-neoforge+mc1.21.1"),
        Map.entry("kaleidoscope_doll","1.4.2-neoforge+mc1.21.1"),
        Map.entry("kaleidoscope_end","1.1.4-neoforge+mc1.21.1"),
        Map.entry("kaleidoscope_lib","1.4.0-neoforge+mc1.21.1"),
        Map.entry("kaleidoscope_nether","1.1.4-neoforge+mc1.21.1"),
        Map.entry("maid_restaurant","0.5.6"),
        Map.entry("motiquies_cookery_bridge","0.3.2"),
        Map.entry("motiquies_restaurant_archive","0.1.1"),
        Map.entry("motiquies_cookery_index","0.1.0"),
        Map.entry("motiquies_nether_quality","0.1.0"),
        Map.entry("motiquies_retry","1.0.0"),
        Map.entry("voicechat","1.21.1-2.6.21"));

    private static boolean pending(Path file) throws IOException {
        if (!Files.isRegularFile(file, LinkOption.NOFOLLOW_LINKS)) return false;
        try (var in=Files.newInputStream(file, LinkOption.NOFOLLOW_LINKS)) {
            byte[] bytes=PackUpdate.CHANNEL.getBytes(StandardCharsets.UTF_8);
            for (byte b : bytes) if (in.read()!=(b&255)) return false;
            int ch=in.read();
            return ch<0 || ch=='\n' || (ch=='\r' && in.read()=='\n');
        }
    }
    static boolean confirm(Path dir, Function<String,String> installed) throws IOException {
        var state=dir.resolve("pending");
        var healthy=dir.resolve("healthy");
        if (!Files.isDirectory(dir, LinkOption.NOFOLLOW_LINKS) || !pending(state)) return false;
        for (var entry:CORE.entrySet()) {
            if (!entry.getValue().equals(installed.apply(entry.getKey()))) return false;
        }
        if (Files.exists(healthy,LinkOption.NOFOLLOW_LINKS)
            && !Files.isRegularFile(healthy,LinkOption.NOFOLLOW_LINKS)) return false;
        var tmp=Files.createTempFile(dir,".healthy-", ".tmp");
        try {
            var data=StandardCharsets.UTF_8.encode(PackUpdate.CHANNEL+"\n");
            try (var channel=FileChannel.open(tmp, StandardOpenOption.WRITE, LinkOption.NOFOLLOW_LINKS)) {
                while (data.hasRemaining()) channel.write(data);
                channel.force(true);
            }
            if (!pending(state) || Files.isSymbolicLink(dir)) return false;
            Files.move(tmp, healthy, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
            return true;
        } finally {
            Files.deleteIfExists(tmp);
        }
    }
}
