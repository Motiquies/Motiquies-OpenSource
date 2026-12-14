package org.motiquies.menus.mixin;

import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.multiplayer.JoinMultiplayerScreen;
import net.minecraft.client.gui.screens.multiplayer.ServerSelectionList;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.network.chat.Component;
import org.motiquies.menus.MenuTheme;
import org.motiquies.menus.RouteNames;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ServerSelectionList.OnlineServerEntry.class)
abstract class ServerRowMixin {
    @Shadow @Final private ServerData serverData;
    @Shadow @Final private JoinMultiplayerScreen screen;
    @Unique private long motiquies$previousClick = -1000;

    @Inject(method = "render", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Ljava/lang/String;IIIZ)I"),
        cancellable = true)
    private void motiquies$renderRegion(GuiGraphics graphics, int index, int y, int x, int width, int height,
                                      int mouseX, int mouseY, boolean hovered, float partialTick, CallbackInfo info) {
        var game = Minecraft.getInstance();
        boolean chinese = game.getLanguageManager().getSelected().startsWith("zh");
        var state = serverData.state();
        long ping = serverData.ping;
        // Use the vanilla status exchange and the vanilla five-bar latency thresholds.
        boolean measured = (state == ServerData.State.SUCCESSFUL || state == ServerData.State.INCOMPATIBLE) && ping >= 0;
        boolean waiting = state == ServerData.State.INITIAL || state == ServerData.State.PINGING;
        int bars = !measured ? 0 : ping < 150 ? 5 : ping < 300 ? 4 : ping < 600 ? 3 : ping < 1000 ? 2 : 1;
        int right = x + width - 8;
        int middle = y + height / 2;
        int top = middle - game.font.lineHeight / 2;
        int signalX = right - 14;
        String latency = measured ? ping + " ms" : waiting ? "…" : "—";
        int textX = signalX - 5 - game.font.width(latency);
        String title = game.font.plainSubstrByWidth(RouteNames.title(serverData, chinese), Math.max(0, textX - x - 16));
        graphics.drawString(game.font, title, x + 8, top,
            hovered ? MenuTheme.controlColor() : MenuTheme.textColor(), false);
        graphics.drawString(game.font, latency, textX, top,
            measured ? MenuTheme.controlColor() : MenuTheme.mutedColor(), false);
        for (int bar = 0; bar < 5; bar++) {
            int left = signalX + bar * 3;
            graphics.fill(left, middle + 4 - (bar + 1) * 2, left + 2, middle + 4,
                bar < bars ? MenuTheme.controlColor() : MenuTheme.lineColor());
        }
        if (hovered && mouseX >= textX - 3 && mouseX <= right + 3) {
            var tooltip = measured ? Component.translatable("screen.motiquies_menus.routes.latency", ping)
                : Component.translatable(waiting ? "screen.motiquies_menus.routes.pinging"
                    : "screen.motiquies_menus.routes.unreachable");
            screen.setTooltipForNextRenderPass(tooltip);
        }
        info.cancel();
    }

    @Inject(method = "mouseClicked", at = @At("HEAD"), cancellable = true)
    private void motiquies$selectRoute(double mouseX, double mouseY, int button, CallbackInfoReturnable<Boolean> info) {
        if (button != 0) {
            info.setReturnValue(false);
            return;
        }
        screen.setSelected((ServerSelectionList.OnlineServerEntry) (Object) this);
        long now = Util.getMillis();
        if (now - motiquies$previousClick < 250) {
            screen.joinSelectedServer();
        }
        motiquies$previousClick = now;
        info.setReturnValue(true);
    }
}
