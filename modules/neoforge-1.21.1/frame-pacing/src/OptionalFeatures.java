package moe.motiquies.framepacing.mix;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import moe.motiquies.framepacing.Tuning;


@Mixin(targets="org.huahua.pr.Content.Compact.DH.DH",remap=false)
abstract class RemoteChoice {
 @Inject(method="EnableDH()V",at=@At("HEAD"),cancellable=true,require=1)
 private static void mq$keepChoice(CallbackInfo c){c.cancel();}
}
@Mixin(net.minecraft.client.gui.screens.TitleScreen.class)
abstract class SkipMultiplayerIntro {
 @Inject(method="init()V",at=@At("HEAD"))
 private void mq$skipSafetyIntro(CallbackInfo ci){net.minecraft.client.Minecraft.getInstance().options.skipMultiplayerWarning=true;}
}
@Pseudo
@Mixin(targets="org.mods.gd656killicon.client.render.HudElementManager",remap=false)
abstract class CombatOverlay {
 @Inject(method="renderOverlay",at=@At("HEAD"),cancellable=true,require=1)
 private static void mq$showKills(CallbackInfo ci){if(!Tuning.COMBAT.on)ci.cancel();}
}

@Pseudo
@Mixin(targets="org.mods.gd656killicon.client.KeyBindings",remap=false)
abstract class OptionalRoster {
 @Inject(method="handleScoreboardKey",at=@At("HEAD"),cancellable=true,require=1)
 private static void mq$roster(CallbackInfo ci){if(!Tuning.ROSTER.on)ci.cancel();}
}
@Pseudo
@Mixin(targets="com.mapsyncer.client.AutoSyncManager",remap=false)
abstract class NoMapOnJoin {
 @Inject(method={"shouldAutoSyncOnJoin","shouldSyncScheduledOnJoin","isJoinAutoSyncEnabled"},at=@At("HEAD"),cancellable=true,require=3)
 private static void mq$manual(CallbackInfoReturnable<Boolean> ci){ci.setReturnValue(false);}
}

@Pseudo
@Mixin(targets="com.mapsyncer.util.ClientMessageHelper",remap=false)
abstract class OptionalMapProgress {
 @Inject(method="sendOverlayMessage",at=@At("HEAD"),cancellable=true,require=1)
 private static void mq$hideProgress(CallbackInfo ci){if(!Tuning.MAP_PROGRESS.on)ci.cancel();}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
