package moe.motiquies.framepacing.mix;
import moe.motiquies.framepacing.Tuning;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import org.spongepowered.asm.mixin.gen.Accessor;
import moe.motiquies.framepacing.Frame;
import net.minecraft.world.level.lighting.*;
import net.minecraft.world.level.chunk.DataLayer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LightLayer;
import net.minecraft.core.SectionPos;

@Mixin(targets="xaero.map.MapWriter",remap=false)
abstract class MapPacing {
 @Redirect(method="onRender",at=@At(value="INVOKE",target="Ljava/lang/Math;min(JJ)J"),require=1,allow=1)
 private long bench$pace(long elapsed,long maximum){
    long raw=Math.min(elapsed,maximum);if(!Tuning.MAP.on){Frame.credit=0;return raw;}
    if(!Frame.ready(net.minecraft.client.Minecraft.getInstance())||raw<1||maximum!=50)return raw;
    
    if(Frame.ticked){
       int defer=Math.min(Math.max(0,(int)raw-2),28-Frame.credit);
       Frame.credit+=defer;return raw-defer;
    }
    int repay=Math.min(Frame.credit,Math.min(5,(int)(maximum-raw)));
    Frame.credit-=repay;
    return raw+repay;
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
