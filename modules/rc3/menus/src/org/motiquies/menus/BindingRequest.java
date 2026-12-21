package org.motiquies.menus;

import java.util.Optional;
import java.util.regex.Pattern;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;

record BindingRequest(String argument, boolean code) {
    private static final String UNBOUND = "disconnect.mineastr.login.not_bound";
    private static final String CODE = "disconnect.mineastr.login.binding_code";
    private static final Pattern SAFE_NAME = Pattern.compile("[A-Za-z0-9_]{1,16}");
    private static final Pattern SAFE_CODE = Pattern.compile("[0-9]{4,16}");
    private static final Pattern LEGACY_CODE = Pattern.compile(
        "(?:\\[MC\\] 该账号尚未绑定。\\n)?绑定验证码：([0-9]{4,16})\\n请在 QQ/Discord 使用 /mc bind \\1");

    static Optional<BindingRequest> from(Component reason, String player) {
        Optional<String> serverCode = documentedCode(reason);
        if (serverCode.isPresent()) return serverCode.map(value -> new BindingRequest(value, true));
        String plain = reason.getString().strip();
        var legacy = LEGACY_CODE.matcher(plain);
        if (legacy.matches()) return Optional.of(new BindingRequest(legacy.group(1), true));
        boolean nameMode = reason.getContents() instanceof TranslatableContents contents && UNBOUND.equals(contents.getKey())
            || "[MC] 该游戏账号尚未在聊天平台绑定，请先使用 /mc bind <游戏名>。".equals(plain)
            || "[MineAstr] 该游戏账号尚未在聊天平台绑定，请先使用 /mc bind <游戏名>。".equals(plain)
            || "[MC] This game account is not bound. Use /mc bind <player name> on QQ/Discord first.".equals(plain);
        return nameMode && SAFE_NAME.matcher(player).matches()
            ? Optional.of(new BindingRequest(player, false)) : Optional.empty();
    }

    private static Optional<String> documentedCode(Component node) {
        if (node.getContents() instanceof TranslatableContents contents && CODE.equals(contents.getKey())) {
            Object[] arguments = contents.getArgs();
            if (arguments.length == 2 && arguments[0] instanceof String first && first.equals(arguments[1])
                && SAFE_CODE.matcher(first).matches()) return Optional.of(first);
        }
        return node.getSiblings().stream().map(BindingRequest::documentedCode)
            .flatMap(Optional::stream).findFirst();
    }

    String command() {
        return "/mc bind " + argument;
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
