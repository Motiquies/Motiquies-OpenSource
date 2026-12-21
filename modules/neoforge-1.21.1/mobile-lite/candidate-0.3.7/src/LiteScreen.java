package org.motiquies.mobilelite;

import java.io.IOException;
import net.neoforged.fml.loading.FMLPaths;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import static org.motiquies.mobilelite.LiteProfile.*;
import static org.motiquies.mobilelite.MobileLite.record;

final class LiteScreen {
    private LiteScreen(){}
    static Values current(){
        var o=Minecraft.getInstance().options;
        return new Values(o.renderDistance().get(),o.framerateLimit().get(),o.biomeBlendRadius().get(),o.particles().get().ordinal());
    }
    static void change(Values from,Values to){
        var o=Minecraft.getInstance().options;
        if(from.view()!=to.view())o.renderDistance().set(to.view());
        if(from.rate()!=to.rate())o.framerateLimit().set(to.rate());
        if(from.blend()!=to.blend())o.biomeBlendRadius().set(to.blend());
        if(from.particles()!=to.particles())o.particles().set(ParticleStatus.values()[to.particles()]);
        if(!from.equals(to))o.save();
    }
    static void savePreset(Values now,Values target,State state,boolean smooth,boolean automatic)throws IOException{
            var minecraft=Minecraft.getInstance();

            if(!current().equals(now)||!read(record()).equals(state))throw new IOException("Stale");
            boolean restore=state.original()!=null;
            if(minecraft.level!=null||minecraft.getConnection()!=null)throw new IOException("Disconnect first");
            Extras before=smooth?Smooth.read():null;
            Extras extraTarget=smooth?(restore?state.extra().restore(before,Smooth.preset()):Smooth.preset()):null;
            if(!restore)write(record(),state,new State(true,now,before,automatic));
            change(now,target);
            if(smooth)Smooth.change(before,extraTarget);
            if(!current().equals(target))throw new IOException("Options did not apply");
            if(!now.equals(target))verifySaved(FMLPaths.GAMEDIR.get().resolve("options.txt"),target);
            if(restore)write(record(),state,automatic?new State(false,null,null,true):new State(state.hidden(),null));
            MobileLite.refreshMode();
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
