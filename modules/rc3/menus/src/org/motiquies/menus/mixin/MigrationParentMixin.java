package org.motiquies.menus.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.options.OptionsScreen;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Pseudo
@Mixin(targets = "org.motiquies.client.MigrationScreen", remap = false)
abstract class MigrationParentMixin {
    @Shadow @Final private Screen parent;

    @ModifyVariable(method = "<init>(Lnet/minecraft/client/gui/screens/Screen;Ljava/nio/file/Path;Ljava/lang/String;)V",
        at = @At("HEAD"), argsOnly = true, ordinal = 0)
    private static Screen motiquies$keepOptionsAsParent(Screen original) {
        return Minecraft.getInstance().screen instanceof OptionsScreen options ? options : original;
    }

    @Inject(method = "init", at = @At("RETURN"))
    private void motiquies$labelOptionsReturn(CallbackInfo info) {
        if (!(parent instanceof OptionsScreen)) return;
        for (var listener : ((Screen) (Object) this).children()) {
            if (listener instanceof Button button && "返回主菜单".equals(button.getMessage().getString())) {
                button.setMessage(Component.translatable("screen.motiquies_menus.back_options"));
            }
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
