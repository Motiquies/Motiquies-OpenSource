package org.motiquies.mobilelite;
import net.minecraft.client.*;
import com.seibel.distanthorizons.core.config.Config;
import com.seibel.distanthorizons.api.enums.rendering.EDhApiRendererMode;
import net.irisshaders.iris.api.v0.IrisApi;
import static org.motiquies.mobilelite.LiteProfile.Extras;

/** Applied before joining from Android title, or manually from the title options. */
final class Smooth {
    static Extras preset(){return new Extras(CloudStatus.OFF.ordinal(),false,false,EDhApiRendererMode.DISABLED.ordinal(),false,false,false,false);}
    static Extras read(){
        var o=Minecraft.getInstance().options;
        return new Extras(o.cloudStatus().get().ordinal(),o.entityShadows().get(),IrisApi.getInstance().getConfig().areShadersEnabled(),
            Config.Client.Advanced.Debugging.rendererMode.get().ordinal(),Config.Common.WorldGenerator.enableDistantGeneration.get(),
            Config.Server.enableServerGeneration.get(),Config.Server.enableRealTimeUpdates.get(),Config.Server.synchronizeOnLoad.get());
    }
    static void change(Extras a,Extras b){
        var game=Minecraft.getInstance();
        if(game.level!=null||game.getConnection()!=null)throw new IllegalStateException("Disconnect first");
        var o=game.options;
        if(a.clouds()!=b.clouds())o.cloudStatus().set(CloudStatus.values()[b.clouds()]);
        if(a.shadows()!=b.shadows())o.entityShadows().set(b.shadows());
        if(a.clouds()!=b.clouds()||a.shadows()!=b.shadows())o.save();
        if(a.dh()!=b.dh())Config.Client.Advanced.Debugging.rendererMode.set(EDhApiRendererMode.values()[b.dh()]);
        if(a.terrain()!=b.terrain())Config.Common.WorldGenerator.enableDistantGeneration.set(b.terrain());
        if(a.generate()!=b.generate())Config.Server.enableServerGeneration.set(b.generate());
        if(a.live()!=b.live())Config.Server.enableRealTimeUpdates.set(b.live());
        if(a.sync()!=b.sync())Config.Server.synchronizeOnLoad.set(b.sync());
        if(a.shaders()!=b.shaders())IrisApi.getInstance().getConfig().setShadersEnabledAndApply(b.shaders());
        if(!read().equals(b))throw new IllegalStateException("Some settings are overridden");
    }
}
