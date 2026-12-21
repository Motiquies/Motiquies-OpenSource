package moe.motiquies.meter.mix;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import moe.motiquies.meter.Meter;
@Mixin(com.mojang.blaze3d.systems.RenderSystem.class)
abstract class Boundary {
 @Inject(method="pollEvents",at=@At("HEAD"),require=1)
 private static void mqs$pollHead(CallbackInfo ci){Meter.mark(5,true);}
 @Inject(method="pollEvents",at=@At("RETURN"),require=1)
 private static void mqs$pollReturn(CallbackInfo ci){Meter.mark(5,false);}
 @Inject(method="flipFrame",at=@At(value="INVOKE",target="Lorg/lwjgl/glfw/GLFW;glfwSwapBuffers(J)V",remap=false),require=1)
 private static void mqs$before(long handle,CallbackInfo ci){Meter.mark(6,true);}
 @Inject(method="flipFrame",at=@At(value="INVOKE",target="Lorg/lwjgl/glfw/GLFW;glfwSwapBuffers(J)V",remap=false,shift=At.Shift.AFTER),require=1)
 private static void mqs$after(long handle,CallbackInfo ci){Meter.mark(6,false);Meter.frame();}
}
@Mixin(net.minecraft.client.Minecraft.class)
abstract class Tick {
 @Inject(method="tick",at=@At("HEAD")) private void mqb$TickHEAD(CallbackInfo ci){Meter.mark(1,true);}
 @Inject(method="tick",at=@At("RETURN")) private void mqb$TickRETURN(CallbackInfo ci){Meter.mark(1,false);}
}
@Mixin(net.minecraft.client.renderer.GameRenderer.class)
abstract class World {
 @Inject(method="renderLevel",at=@At("HEAD")) private void mqb$WorldHEAD(CallbackInfo ci){Meter.mark(2,true);}
 @Inject(method="renderLevel",at=@At("RETURN")) private void mqb$WorldRETURN(CallbackInfo ci){Meter.mark(2,false);}
}
@org.spongepowered.asm.mixin.Pseudo
@Mixin(targets="net.caffeinemc.mods.sodium.client.render.SodiumWorldRenderer",remap=false)
abstract class Blocks {
 @Inject(method="renderBlockEntities",at=@At("HEAD")) private void mqb$BlocksHEAD(CallbackInfo ci){Meter.mark(3,true);}
 @Inject(method="renderBlockEntities",at=@At("RETURN")) private void mqb$BlocksRETURN(CallbackInfo ci){Meter.mark(3,false);}
}
@Mixin(net.minecraft.client.gui.Gui.class)
abstract class Hud {
 @Inject(method="render",at=@At("HEAD")) private void mqb$HudHEAD(CallbackInfo ci){Meter.mark(4,true);}
 @Inject(method="render",at=@At("RETURN")) private void mqb$HudRETURN(CallbackInfo ci){Meter.mark(4,false);}
}
@Mixin(net.minecraft.world.level.Level.class)
abstract class BlockTick {
 @Inject(method="tickBlockEntities",at=@At("HEAD")) private void mqb$BlockTickHEAD(CallbackInfo ci){Meter.mark(7,true);}
 @Inject(method="tickBlockEntities",at=@At("RETURN")) private void mqb$BlockTickRETURN(CallbackInfo ci){Meter.mark(7,false);}
}
@Mixin(net.minecraft.client.multiplayer.ClientLevel.class)
abstract class Entities {
 @Inject(method="tickEntities",at=@At("HEAD")) private void mqb$EntitiesHEAD(CallbackInfo ci){Meter.mark(8,true);}
 @Inject(method="tickEntities",at=@At("RETURN")) private void mqb$EntitiesRETURN(CallbackInfo ci){Meter.mark(8,false);}
}
@Mixin(net.minecraft.client.player.LocalPlayer.class)
abstract class Player {
 @Inject(method="tick",at=@At("HEAD")) private void mqb$PlayerHEAD(CallbackInfo ci){Meter.mark(9,true);}
 @Inject(method="tick",at=@At("RETURN")) private void mqb$PlayerRETURN(CallbackInfo ci){Meter.mark(9,false);}
}
@Mixin(net.minecraft.client.particle.ParticleEngine.class)
abstract class Particle {
 @Inject(method="tick",at=@At("HEAD")) private void mqb$ParticleHEAD(CallbackInfo ci){Meter.mark(10,true);}
 @Inject(method="tick",at=@At("RETURN")) private void mqb$ParticleRETURN(CallbackInfo ci){Meter.mark(10,false);}
}
@Mixin(net.minecraft.client.renderer.texture.TextureManager.class)
abstract class Texture {
 @Inject(method="tick",at=@At("HEAD")) private void mqb$TextureHEAD(CallbackInfo ci){Meter.mark(11,true);}
 @Inject(method="tick",at=@At("RETURN")) private void mqb$TextureRETURN(CallbackInfo ci){Meter.mark(11,false);}
}
@Mixin(net.minecraft.client.Minecraft.class)
abstract class Input {
 @Inject(method="handleKeybinds",at=@At("HEAD")) private void mqb$InputHEAD(CallbackInfo ci){Meter.mark(12,true);}
 @Inject(method="handleKeybinds",at=@At("RETURN")) private void mqb$InputRETURN(CallbackInfo ci){Meter.mark(12,false);}
}
@Mixin(net.minecraft.client.renderer.GameRenderer.class)
abstract class Gpu {
 @Inject(method="render",at=@At("HEAD")) private void mq$begin(CallbackInfo ci){Meter.render(true);}
 @Inject(method="render",at=@At("RETURN")) private void mq$end(CallbackInfo ci){Meter.render(false);}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-meter
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-meter/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
