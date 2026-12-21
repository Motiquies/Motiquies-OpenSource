package org.motiquies.synaxiswiring;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.verr1.synaxis.content.blocks.controlchair.ControlChairBlockEntity;
import com.verr1.synaxis.foundation.controllerwire.ControllerWireNetworkManager;
import com.verr1.synaxis.foundation.network.SynaxisPackets;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;

import java.util.Map;
import java.util.Objects;
import java.util.UUID;

public final class ChairAccess {
    public static final int DRIVE = 1;
    public static final int WIRE = 2;
    private static final int ALL = DRIVE | WIRE;
    private static final String GRANTS = "MotiquiesSynaxisWireGrants";
    private static final Map<String, Integer> ROLES = Map.of("drive", DRIVE, "wire", WIRE, "all", ALL);

    private ChairAccess() {}

    public static boolean has(ControlChairBlockEntity chair, UUID player, int right) {
        return SurvivalWiring.ownsChair(chair, player) || (rights(grants(chair), player.toString()) & right) == right;
    }

    static LiteralArgumentBuilder<CommandSourceStack> command() {
        return Commands.literal("motiquies-wire")
                .then(Commands.literal("list").executes(ChairAccess::list))
                .then(changeCommand("grant", true))
                .then(changeCommand("revoke", false));
    }

    private static LiteralArgumentBuilder<CommandSourceStack> changeCommand(String name, boolean grant) {
        var target = Commands.argument("player", StringArgumentType.word()).suggests((context, builder) -> {
            String input = builder.getRemainingLowerCase();
            for (var player : context.getSource().getServer().getPlayerList().getPlayers()) {
                String username = player.getGameProfile().getName();
                if (username.toLowerCase(java.util.Locale.ROOT).startsWith(input)) builder.suggest(username);
            }
            return builder.buildFuture();
        });
        ROLES.forEach((role, right) -> target.then(Commands.literal(role).executes(context -> change(context, right, grant))));
        return Commands.literal(name).then(target);
    }

    private static int change(CommandContext<CommandSourceStack> context, int right, boolean grant) throws CommandSyntaxException {
        var chair = lookedAtOwnedChair(context.getSource());
        if (chair == null) return 0;
        var name = StringArgumentType.getString(context, "player");
        var online = context.getSource().getServer().getPlayerList().getPlayerByName(name);
        UUID target = online == null ? parseUuid(name) : online.getUUID();
        if (target == null || SurvivalWiring.ownsChair(chair, target)) {
            context.getSource().sendFailure(Component.literal("请输入其他在线玩家的名字，或其游戏 UUID。"));
            return 0;
        }
        var entries = grants(chair);
        String key = target.toString();
        int previous = rights(entries, key);
        int next = grant ? previous | right : previous & ~right;
        if (previous == 0 && next != 0 && entries.size() >= 128) {
            context.getSource().sendFailure(Component.literal("这张控制椅的授权名单已满，请先撤销旧授权。"));
            return 0;
        }
        if (next == 0) entries.remove(key);
        else {
            var entry = entries.getCompound(key);
            entry.putInt("Rights", next);
            if (online != null) entry.putString("Name", online.getGameProfile().getName());
            entries.put(key, entry);
        }
        var data = new CompoundTag();
        data.putUUID("Owner", SurvivalWiring.chairOwner(chair));
        data.put("Players", entries);
        chair.getPersistentData().put(GRANTS, data);
        chair.setChanged();
        if (!grant && (next & DRIVE) == 0 && target.equals(chair.currentPilotId())) {
            ControllerWireNetworkManager.clearSignals(context.getSource().getLevel(), chair.getBlockPos());
        }
        context.getSource().sendSuccess(() -> Component.literal("控制椅授权已更新，" + name + " 当前权限为 " + role(next) + "。"), false);
        return 1;
    }

    private static int list(CommandContext<CommandSourceStack> context) throws CommandSyntaxException {
        var chair = lookedAtOwnedChair(context.getSource());
        if (chair == null) return 0;
        var entries = grants(chair);
        context.getSource().sendSuccess(() -> Component.literal("这张控制椅有 " + entries.size() + " 位授权玩家。"), false);
        for (String key : entries.getAllKeys().stream().sorted().toList()) {
            var entry = entries.getCompound(key);
            context.getSource().sendSuccess(() -> Component.literal(entry.getString("Name") + " " + key + " · " + role(rights(entries, key))), false);
        }
        return 1;
    }

    private static ControlChairBlockEntity lookedAtOwnedChair(CommandSourceStack source) throws CommandSyntaxException {
        var player = source.getPlayerOrException();
        if (!player.isSpectator() && player.getAbilities().mayBuild
                && player.pick(player.blockInteractionRange(), 1, false) instanceof BlockHitResult hit && hit.getType() == HitResult.Type.BLOCK
                && SurvivalWiring.canReachChair(player, hit.getBlockPos())
                && player.serverLevel().getBlockEntity(hit.getBlockPos()) instanceof ControlChairBlockEntity chair
                && SurvivalWiring.ownsChair(chair, player.getUUID())) return chair;
        source.sendFailure(Component.literal("请靠近并瞄准一张属于你的控制椅。"));
        return null;
    }

    private static CompoundTag grants(ControlChairBlockEntity chair) {
        var stored = chair.getPersistentData().getCompound(GRANTS);
        if (!stored.hasUUID("Owner") || !SurvivalWiring.ownsChair(chair, stored.getUUID("Owner"))) return new CompoundTag();
        return stored.getCompound("Players");
    }

    private static int rights(CompoundTag entries, String key) {
        return entries.contains(key, Tag.TAG_COMPOUND) ? entries.getCompound(key).getInt("Rights") & ALL : 0;
    }

    public static void clearForOwnerChange(ControlChairBlockEntity chair, UUID nextOwner) {
        var previousOwner = SurvivalWiring.chairOwner(chair);
        if (Objects.equals(nextOwner, previousOwner)) return;
        chair.getPersistentData().remove(GRANTS);
        if (previousOwner != null && chair.getLevel() instanceof ServerLevel level
                && ControllerWireNetworkManager.removeAllFromSource(level, chair.getBlockPos())) {
            SynaxisPackets.syncControllerWireInDimension(level);
        }
    }

    private static UUID parseUuid(String value) {
        try {
            return UUID.fromString(value);
        } catch (IllegalArgumentException ignored) {
            return null;
        }
    }

    private static String role(int value) {
        return switch (value) {
            case DRIVE -> "驾驶";
            case WIRE -> "接线";
            case ALL -> "驾驶和接线";
            default -> "无";
        };
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-survival-wiring
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-survival-wiring/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
