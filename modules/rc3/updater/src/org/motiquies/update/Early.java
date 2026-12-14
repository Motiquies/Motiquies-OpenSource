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
