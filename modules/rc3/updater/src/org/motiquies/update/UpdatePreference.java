package org.motiquies.update;

import java.io.IOException;
import java.nio.file.*;
import java.nio.channels.FileChannel;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;

public final class UpdatePreference {
    private UpdatePreference() {}
    private static Path file(Path game) {
        return game.resolve("config").resolve("motiquies-auto-update.txt");
    }
    public static boolean enabled(Path game) {
        Path path=file(game);
        try {
            if (Files.isSymbolicLink(path.getParent())) return false;
            if (Files.notExists(path,LinkOption.NOFOLLOW_LINKS)) return true;
            return Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS) && Files.size(path)<32
                && "on".equals(Files.readString(path).strip());
        } catch (IOException|SecurityException e) {return false;}
    }
    public static void save(Path game,boolean enabled)throws IOException {
        Path path=file(game);
        if (Files.isSymbolicLink(path.getParent())||Files.isSymbolicLink(path)) throw new IOException("link");
        Files.createDirectories(path.getParent());
        Path tmp=Files.createTempFile(path.getParent(),".motiquies-setting-",".tmp");
        try {
            try(var out=FileChannel.open(tmp,StandardOpenOption.WRITE)){
                var buf=ByteBuffer.wrap((enabled?"on\n":"off\n").getBytes(StandardCharsets.UTF_8));
                while(buf.hasRemaining())out.write(buf);
                out.force(true);
            }
            Files.move(tmp,path,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
        } finally {Files.deleteIfExists(tmp);}
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/updater
 * Purpose, provenance and license terms: see modules/rc3/updater/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
