package org.motiquies.update;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforgespi.locating.*;
import net.neoforged.neoforgespi.ILaunchContext;
public final class Early implements IModFileCandidateLocator {
    public int getPriority(){return 999;}
    public void findCandidates(ILaunchContext ctx, IDiscoveryPipeline pipeline) {
        var root=FMLPaths.GAMEDIR.get().toAbsolutePath().normalize();
        if (!FMLPaths.MODSDIR.get().toAbsolutePath().normalize().equals(root.resolve("mods"))) return;
        try { Boot.run(root); }
        catch(Exception e) { throw new IllegalStateException("Cannot safely load an incomplete update", e); }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/updater
 * Purpose, provenance and license terms: see modules/rc3/updater/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
