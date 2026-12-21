package moe.motiquies.framepacing.mix;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import moe.motiquies.framepacing.Frame;
@Mixin(targets="net.caffeinemc.mods.sodium.client.render.SodiumWorldRenderer",remap=false,priority=500)
abstract class BlockPhase {
 @Inject(method="renderBlockEntities",at=@At("HEAD"),require=1,remap=false)
 private void mqIn8(CallbackInfo ci){Frame.depth++;}
 @Inject(method="renderBlockEntities",at=@At("RETURN"),require=1,remap=false)
 private void mqOut8(CallbackInfo ci){Frame.depth--;}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
