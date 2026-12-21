package org.motiquies.menus.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Renderable;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.narration.NarratableEntry;
import net.minecraft.client.gui.screens.ConnectScreen;
import net.minecraft.client.gui.screens.LevelLoadingScreen;
import net.minecraft.client.gui.screens.ProgressScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.multiplayer.JoinMultiplayerScreen;
import org.motiquies.menus.MenuTheme;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(Screen.class)
abstract class ScreenMixin {
    @Shadow
    protected abstract <T extends GuiEventListener & Renderable & NarratableEntry> T addRenderableWidget(T widget);

    @Inject(method = "rebuildWidgets", at = @At("TAIL"))
    private void motiquies$restoreThemeButton(CallbackInfo info) {
        motiquies$placeThemeButton();
    }

    @Inject(method = "resize", at = @At("TAIL"))
    private void motiquies$repositionThemeButton(Minecraft game, int width, int height, CallbackInfo info) {
        motiquies$placeThemeButton();
    }

    private void motiquies$placeThemeButton() {
        var toggle = MenuTheme.themeButtonIfMissing((Screen) (Object) this);
        if (toggle != null) addRenderableWidget(toggle);
    }

    @Inject(method = "renderBackground", at = @At("HEAD"), cancellable = true)
    private void motiquies$drawMenuBackground(GuiGraphics graphics, int mouseX, int mouseY,
                                             float partialTick, CallbackInfo info) {
        Screen screen = (Screen) (Object) this;
        if (screen instanceof JoinMultiplayerScreen) {
            MenuTheme.draw(graphics, screen, mouseX, mouseY);
            info.cancel();
        } else if (screen instanceof ConnectScreen || screen instanceof LevelLoadingScreen || screen instanceof ProgressScreen) {
            MenuTheme.drawLoadingBackground(graphics, screen);
            info.cancel();
        } else {
            Minecraft game = Minecraft.getInstance();
            if (MenuTheme.themed(screen) || game.isGameLoadFinished() && game.level == null) {
                MenuTheme.drawDefaultBackground(graphics, screen, mouseX, mouseY);
                info.cancel();
            }
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
