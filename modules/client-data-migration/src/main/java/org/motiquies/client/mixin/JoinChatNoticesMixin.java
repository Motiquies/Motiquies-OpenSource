package org.motiquies.client.mixin;

import net.minecraft.client.GuiMessageTag;
import net.minecraft.client.gui.components.ChatComponent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MessageSignature;
import org.motiquies.client.JoinChatNotices;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ChatComponent.class)
abstract class JoinChatNoticesMixin {
    @Inject(method = "addMessage(Lnet/minecraft/network/chat/Component;Lnet/minecraft/network/chat/MessageSignature;"
            + "Lnet/minecraft/client/GuiMessageTag;)V", at = @At("HEAD"), cancellable = true)
    private void motiquies$hideJoinNotice(Component message, MessageSignature signature, GuiMessageTag tag,
                                         CallbackInfo callback) {
        if (signature == null && (GuiMessageTag.system().equals(tag) || GuiMessageTag.systemSinglePlayer().equals(tag))
                && JoinChatNotices.shouldHide(message)) callback.cancel();
    }
}

/*
 * Motiquies Open Source component source: modules/client-data-migration
 * Purpose, provenance and license terms: see modules/client-data-migration/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
