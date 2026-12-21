package org.motiquies.synaxiscompat;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.verr1.synaxis.foundation.blockentity.NetworkBlockEntityAccess;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.coordinates.BlockPosArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.level.BlockEvent;

import java.util.UUID;

@Mod(PanelOwnerCompat.ID)
public final class PanelOwnerCompat {
    public static final String ID = "motiquies_synaxis_panel_owner";
    public static final String OWNER_KEY = "MotiquiesSynaxisPanelOwner";

    public PanelOwnerCompat() {
        NeoForge.EVENT_BUS.register(this);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void recordPlacer(BlockEvent.EntityPlaceEvent event) {
        if (event.getEntity() instanceof ServerPlayer player && event.getLevel() instanceof Level level) {
            assign(level, event.getPos(), player.getUUID());
        }
    }

    @SubscribeEvent
    public void registerCommands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("motiquies-synaxis-owner")
                .requires(source -> source.hasPermission(2))
                .then(OwnerBatch.command())
                .then(Commands.argument("pos", BlockPosArgument.blockPos())
                        .then(Commands.argument("owner-uuid", StringArgumentType.word()).executes(context -> {
                            UUID ownerId;
                            try {
                                ownerId = UUID.fromString(StringArgumentType.getString(context, "owner-uuid"));
                            } catch (IllegalArgumentException e) {
                                context.getSource().sendFailure(Component.literal("Invalid verified owner UUID"));
                                return 0;
                            }
                            BlockPos pos = BlockPosArgument.getLoadedBlockPos(context, "pos");
                            if (!assign(context.getSource().getLevel(), pos, ownerId)) {
                                context.getSource().sendFailure(Component.literal("Expected a Synaxis block entity at that position"));
                                return 0;
                            }
                            context.getSource().sendSuccess(() -> Component.literal("Assigned Synaxis panel owner at " + pos.toShortString() + " to " + ownerId), true);
                            return 1;
                        }))));
    }

    private static boolean assign(Level level, BlockPos pos, UUID owner) {
        BlockEntity block = level.getBlockEntity(pos);
        if (!(block instanceof NetworkBlockEntityAccess)) return false;
        setOwner(block, owner);
        return true;
    }

    static void setOwner(BlockEntity block, UUID owner) {
        if (owner == null) block.getPersistentData().remove(OWNER_KEY);
        else block.getPersistentData().putUUID(OWNER_KEY, owner);
        block.setChanged();
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/synaxis-panel-owner
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/synaxis-panel-owner/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
