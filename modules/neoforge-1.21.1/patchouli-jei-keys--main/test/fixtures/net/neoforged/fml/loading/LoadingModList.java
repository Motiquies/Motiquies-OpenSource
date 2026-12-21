package net.neoforged.fml.loading;
import net.neoforged.fml.loading.moddiscovery.ModFileInfo;
public final class LoadingModList {
    private static final LoadingModList INSTANCE=new LoadingModList();
    public static boolean jeiPresent=true,available=true;
    public static LoadingModList get(){return available?INSTANCE:null;}
    public ModFileInfo getModFileById(String id){return jeiPresent&&id.equals("jei")?new ModFileInfo():null;}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/patchouli-jei-keys--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/patchouli-jei-keys--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
