package org.xiyu.yee.xiyuslogin.compat;

import java.util.Collections;
import java.util.Set;
import java.util.WeakHashMap;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import org.xiyu.yee.xiyuslogin.manager.AuthManager;

public final class PremiumPasswordReminder {
    private static final Set<ServerPlayer> REMINDED =
            Collections.synchronizedSet(Collections.newSetFromMap(new WeakHashMap<>()));

    private PremiumPasswordReminder() {}

    public static void afterVerifiedLogin(AuthManager auth, ServerPlayer player) {
        if (auth.getPlayerDataManager().isPlayerRegistered(player.getGameProfile().getName()) || !REMINDED.add(player)) {
            return;
        }
        player.sendSystemMessage(Component.literal(
                "尚未设置本服密码。现在可在游戏内用 /register <新密码> <重复新密码> 设置。"
                        + "设置成功后，正版验证失败时可用相同玩家名离线连接，再按提示用 /login 登录。"));
        player.sendSystemMessage(Component.literal(
                "No server password is set. Use /register <new password> <repeat password> in Minecraft. "
                        + "Once set, you can use the same player name and /login if the Minecraft account check fails."));
    }
}

/*
 * Motiquies Open Source archived source: archive/rc4c-handoff/premium-reminder
 * Purpose, inputs and license notes: see archive/rc4c-handoff/premium-reminder/README.md and archive/README.md.
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
