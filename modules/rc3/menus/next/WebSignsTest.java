package org.motiquies.menus;

import java.nio.file.*;
import java.util.Map;

/** Core IDs and versions verified against the installed web-sign RC3 client. */
public final class WebSignsTest {
    public static void main(String[] args) throws Exception {
        var actual = Map.of("motiquies_menus","0.2.7","motiquies_mobile_lite","0.2.2",
            "createfactorycontroller","1.2.4-neoforge-1.21.1",
            "dndesires","2.3a-BETA","immersive_paintings","0.7.15");
        Path d=Files.createTempDirectory(Path.of("build"),"web-signs-");
        Path flag=d.resolve("healthy");
        Files.writeString(d.resolve("pending"),"3.4.0-RC3\n");
        boolean corrected=args[0].equals("corrected");
        if (UpdateConfirmation.confirm(d,actual::get)!=corrected || Files.exists(flag)!=corrected)
            throw new AssertionError(args[0]);
        if (!corrected) return;
        if (!Files.readString(flag).equals("3.4.0-RC3\n")) throw new AssertionError();
        Files.delete(flag);
        for (String id : actual.keySet()) {
            if(UpdateConfirmation.confirm(d,k -> id.equals(k)?"":actual.get(k)) || Files.exists(flag))
                throw new AssertionError(id);
        }
        Files.writeString(d.resolve("pending"),"3.4.0-RC2\n");
        if (UpdateConfirmation.confirm(d,actual::get) || Files.exists(flag)) throw new AssertionError();
    }
}
