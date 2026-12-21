package org.motiquies.menus.mixin;

import net.minecraft.client.gui.screens.multiplayer.ServerSelectionList;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ServerSelectionList.class)
abstract class RouteEntriesMixin {
    @ModifyArg(method = "<init>", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/client/gui/components/ObjectSelectionList;<init>(Lnet/minecraft/client/Minecraft;IIII)V"),
        index = 4)
    private static int motiquies$rowHeight(int nativeHeight) {
        return 20;
    }

    @Inject(method = "refreshEntries", at = @At("RETURN"))
    private void motiquies$onlyConfiguredRoutes(CallbackInfo info) {
        var list = (ServerSelectionList) (Object) this;
        list.children().removeIf(entry -> !(entry instanceof ServerSelectionList.OnlineServerEntry));
    }

    @Inject(method = "getRowWidth", at = @At("HEAD"), cancellable = true)
    private void motiquies$adaptRowWidth(CallbackInfoReturnable<Integer> info) {
        info.setReturnValue(((ServerSelectionList) (Object) this).getWidth() - 14);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
