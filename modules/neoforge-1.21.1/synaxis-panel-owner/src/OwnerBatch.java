package org.motiquies.synaxiscompat;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.verr1.synaxis.foundation.blockentity.NetworkBlockEntityAccess;
import dev.ryanhcode.sable.Sable;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.coordinates.BlockPosArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;
import java.util.UUID;

final class OwnerBatch {
    private static final Gson JSON = new GsonBuilder().setPrettyPrinting().serializeNulls().create();
    private static final Set<String> FIELDS = Set.of("dimension", "x", "y", "z", "blockEntity", "subLevel", "expectedOwner", "owner");
    private static final int MAX_ENTRIES = 1024;

    private OwnerBatch() {}

    static LiteralArgumentBuilder<CommandSourceStack> command() {
        var scope = Commands.argument("scope", StringArgumentType.word()).executes(context -> generate(context.getSource(),
                StringArgumentType.getString(context, "plan"), BlockPosArgument.getLoadedBlockPos(context, "from"),
                BlockPosArgument.getLoadedBlockPos(context, "to"), StringArgumentType.getString(context, "owner"),
                StringArgumentType.getString(context, "scope")));
        var owner = Commands.argument("owner", StringArgumentType.word()).then(scope);
        var selection = Commands.argument("from", BlockPosArgument.blockPos())
                .then(Commands.argument("to", BlockPosArgument.blockPos()).then(owner));
        var plan = Commands.literal("plan").then(Commands.argument("plan", StringArgumentType.word()).then(selection));
        return Commands.literal("batch").then(plan).then(planCommand("check", false)).then(planCommand("apply", true));
    }

    private static int generate(CommandSourceStack source, String name, BlockPos from, BlockPos to, String owner, String scope) {
        try {
            var output = planPath(source, name);
            UUID player = canonicalUuid(owner);
            UUID body = scope.equals("ground") ? null : canonicalUuid(scope);
            long width = Math.abs((long) from.getX() - to.getX()) + 1;
            long height = Math.abs((long) from.getY() - to.getY()) + 1;
            long length = Math.abs((long) from.getZ() - to.getZ()) + 1;
            if (width > 32768 || height > 32768 || length > 32768 || width * height * length > 32768) {
                throw new IllegalArgumentException("selection exceeds 32768 block positions");
            }
            var level = source.getLevel();
            var rows = new JsonArray();
            for (BlockPos pos : BlockPos.betweenClosed(from, to)) {
                if (level.isOutsideBuildHeight(pos) || !level.hasChunkAt(pos)) {
                    throw new IllegalArgumentException("selection contains unloaded or invalid positions");
                }
                var block = level.getBlockEntity(pos);
                if (!(block instanceof NetworkBlockEntityAccess)) continue;
                if (block.getPersistentData().contains(PanelOwnerCompat.OWNER_KEY)) continue;
                var sublevel = Sable.HELPER.getContaining(level, pos);
                if (!Objects.equals(sublevel == null ? null : sublevel.getUniqueId(), body)) continue;
                if (rows.size() == MAX_ENTRIES) throw new IllegalArgumentException("selection exceeds " + MAX_ENTRIES + " devices");
                var row = new JsonObject();
                row.addProperty("dimension", level.dimension().location().toString());
                row.addProperty("x", pos.getX());
                row.addProperty("y", pos.getY());
                row.addProperty("z", pos.getZ());
                row.addProperty("blockEntity", BuiltInRegistries.BLOCK_ENTITY_TYPE.getKey(block.getType()).toString());
                row.addProperty("subLevel", body == null ? null : body.toString());
                row.add("expectedOwner", com.google.gson.JsonNull.INSTANCE);
                row.addProperty("owner", player.toString());
                rows.add(row);
            }
            if (rows.isEmpty()) throw new IllegalArgumentException("no unowned Synaxis devices in the requested scope");
            Files.createDirectories(output.getParent());
            Files.writeString(output, JSON.toJson(rows) + "\n", StandardCharsets.UTF_8, StandardOpenOption.CREATE_NEW);
            source.sendSuccess(() -> Component.literal("Synaxis owner batch: exported " + rows.size() + " unowned devices to " + name + ".json"), false);
            return rows.size();
        } catch (IOException | RuntimeException exception) {
            source.sendFailure(Component.literal("Synaxis owner batch plan rejected: " + exception.getMessage()));
            return 0;
        }
    }

    private static Path planPath(CommandSourceStack source, String plan) {
        if (!plan.matches("[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}")) {
            throw new IllegalArgumentException("Expected a plan name with letters, digits, underscores or hyphens");
        }
        return source.getServer().getServerDirectory().resolve("config").resolve("motiquies-synaxis-owners").resolve(plan + ".json");
    }

    private static LiteralArgumentBuilder<CommandSourceStack> planCommand(String literal, boolean apply) {
        return Commands.literal(literal).then(Commands.argument("plan", StringArgumentType.word())
                .executes(context -> run(context.getSource(), StringArgumentType.getString(context, "plan"), apply)));
    }

    private static int run(CommandSourceStack source, String plan, boolean apply) {
        try {
            Path input = planPath(source, plan);
            if (!Files.isRegularFile(input, LinkOption.NOFOLLOW_LINKS) || Files.size(input) > 512 * 1024) {
                throw new IllegalArgumentException("Plan missing or larger than 512 KiB: " + plan);
            }
            JsonElement contents = JsonParser.parseString(Files.readString(input, StandardCharsets.UTF_8));
            if (!contents.isJsonArray()) throw new IllegalArgumentException("Plan must be a JSON array");
            JsonArray entries = contents.getAsJsonArray();
            if (entries.isEmpty() || entries.size() > MAX_ENTRIES) {
                throw new IllegalArgumentException("Plan must contain 1 to " + MAX_ENTRIES + " entries");
            }
            List<Change> changes = preflight(source, entries);
            if (changes.isEmpty()) {
                source.sendSuccess(() -> Component.literal("Synaxis owner batch: no changes"), false);
                return 1;
            }
            if (!apply) {
                source.sendSuccess(() -> Component.literal("Synaxis owner batch: " + changes.size() + " changes validated"), false);
                return 1;
            }
            String undo = "undo-" + UUID.randomUUID();
            JsonArray reverse = new JsonArray();
            changes.forEach(change -> {
                var row = change.row().deepCopy();
                row.add("expectedOwner", change.row().get("owner"));
                row.add("owner", change.row().get("expectedOwner"));
                reverse.add(row);
            });
            Files.writeString(input.resolveSibling(undo + ".json"), JSON.toJson(reverse) + "\n", StandardCharsets.UTF_8, StandardOpenOption.CREATE_NEW);
            changes.forEach(change -> PanelOwnerCompat.setOwner(change.block(), change.owner()));
            source.sendSuccess(() -> Component.literal("Synaxis owner batch: applied " + changes.size() + " changes, undo plan " + undo), false);
            return changes.size();
        } catch (IOException | RuntimeException exception) {
            source.sendFailure(Component.literal("Synaxis owner batch rejected: " + exception.getMessage()));
            return 0;
        }
    }

    private static List<Change> preflight(CommandSourceStack source, JsonArray rows) {
        var result = new ArrayList<Change>();
        var seen = new HashSet<Location>();
        for (int index = 0; index < rows.size(); index++) {
            try {
                JsonObject row = rows.get(index).getAsJsonObject();
                if (!row.keySet().equals(FIELDS)) throw new IllegalArgumentException("unexpected or missing fields");
                ResourceKey<Level> dimension = ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(row.get("dimension").getAsString()));
                BlockPos pos = new BlockPos(row.get("x").getAsBigDecimal().intValueExact(), row.get("y").getAsBigDecimal().intValueExact(),
                        row.get("z").getAsBigDecimal().intValueExact());
                if (!seen.add(new Location(dimension, pos))) throw new IllegalArgumentException("duplicate destination " + pos.toShortString());
                var level = source.getServer().getLevel(dimension);
                if (level == null || level.isOutsideBuildHeight(pos) || !level.hasChunkAt(pos)) {
                    throw new IllegalArgumentException("unloaded or invalid destination " + pos.toShortString());
                }
                BlockEntity block = level.getBlockEntity(pos);
                if (!(block instanceof NetworkBlockEntityAccess) || !BuiltInRegistries.BLOCK_ENTITY_TYPE.getKey(block.getType()).toString().equals(row.get("blockEntity").getAsString())) {
                    throw new IllegalArgumentException("expected Synaxis block entity missing at " + pos.toShortString());
                }
                var sublevel = Sable.HELPER.getContaining(level, pos);
                if (!Objects.equals(sublevel == null ? null : sublevel.getUniqueId(), uuid(row.get("subLevel")))) {
                    throw new IllegalArgumentException("sublevel identity differs at " + pos.toShortString());
                }
                UUID before = uuid(row.get("expectedOwner"));
                UUID after = uuid(row.get("owner"));
                var data = block.getPersistentData();
                if (data.contains(PanelOwnerCompat.OWNER_KEY) && !data.hasUUID(PanelOwnerCompat.OWNER_KEY)) {
                    throw new IllegalArgumentException("invalid stored owner at " + pos.toShortString());
                }
                UUID current = data.hasUUID(PanelOwnerCompat.OWNER_KEY) ? data.getUUID(PanelOwnerCompat.OWNER_KEY) : null;
                if (!Objects.equals(current, before)) throw new IllegalArgumentException("expected owner differs at " + pos.toShortString());
                if (!Objects.equals(before, after)) result.add(new Change(block, after, row));
            } catch (RuntimeException exception) {
                throw new IllegalArgumentException("entry " + (index + 1) + " " + exception.getMessage());
            }
        }
        return result;
    }

    private static UUID uuid(JsonElement element) {
        return element.isJsonNull() ? null : canonicalUuid(element.getAsString());
    }

    private static UUID canonicalUuid(String text) {
        UUID uuid = UUID.fromString(text);
        if (!text.equalsIgnoreCase(uuid.toString())) throw new IllegalArgumentException("expected canonical UUID");
        return uuid;
    }

    private record Location(ResourceKey<Level> dimension, BlockPos position) {}
    private record Change(BlockEntity block, UUID owner, JsonObject row) {}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-panel-owner
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-panel-owner/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
