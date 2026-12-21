package org.motiquies.menus;

import java.nio.file.*;
import java.util.Map;
import java.util.List;

public class UpdateConfirmationTest {
    private static int passed;
    private static void require(boolean ok) {
        if (!ok) throw new AssertionError("Failed at "+passed);
        ++passed;
    }
    public static void main(String[] args) throws Exception {
        Path dir=Files.createTempDirectory(Path.of("build"),"confirmation-");
        Path pending=dir.resolve("pending"), target=dir.resolve("healthy");
        String v="3.4.0-RC3";
        var core=Map.of("motiquies_menus","0.2.7", "motiquies_signs","0.3.0",
                  "createfactorycontroller","1.2.4-neoforge-1.21.1",
                  "dndesires","2.3a-BETA", "immersive_paintings","0.7.15");
        require(!UpdateConfirmation.confirm(dir,core::get));
        for (String bad:List.of("","3.4.0-RC2\n","3.4.0-RC30\n",v+" "," "+v,"\n"+v,"\ufeff"+v,v+"\rjunk",v+"\tmore")) {
            Files.writeString(pending,bad);
            require(!UpdateConfirmation.confirm(dir,core::get)&&!Files.exists(target));
        }
        Files.writeString(pending,v+"\n");
        for (var id:core.keySet()) require(!UpdateConfirmation.confirm(dir,k -> id.equals(k)?"":core.get(k))&&!Files.exists(target));
        Files.writeString(target,"stale");
        for(String val:List.of(v,v+"\n",v+"\r\n",v+"\nbackup-1\n")) {
            Files.writeString(pending,val);
            require(UpdateConfirmation.confirm(dir,core::get)&&Files.readString(target).equals(v+"\n"));
        }
        try(var files=Files.list(dir)) { require(files.count()==2); }
        require(UpdatePreference.enabled(dir));
        UpdatePreference.save(dir,false);
        require(!UpdatePreference.enabled(dir));
        UpdatePreference.save(dir,true);
        require(UpdatePreference.enabled(dir));
        for (String targetVersion:List.of("3.4.0-RC2","3.4.0-RC3","3.4.0-RC4","3.4.0","3.5.0-Beta1")) {
            String html="<span class=\"text-zh\">"+targetVersion+" 客户端</span>";
            boolean newer=!targetVersion.equals(v)&&!targetVersion.endsWith("RC2");
            require(PackUpdate.available(html).equals(newer ? targetVersion : ""));
        }
        System.out.println("Passed "+passed+" checks for confirmation, auto-update switch and website release ordering.");
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
