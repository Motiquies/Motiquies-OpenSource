package org.motiquies.moon;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

@Mod("motiquies_legacy_moon_transfer")
public final class LegacyMoonTransfer {
    public static final String ROOT = "motiquies_moon_transfer";

    public LegacyMoonTransfer() {
        NeoForge.EVENT_BUS.addListener(this::register);
    }

    private void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal(ROOT)
                .requires(source -> source.hasPermission(2))
                .then(Commands.literal("go").executes(context -> transfer(context.getSource(), true)))
                .then(Commands.literal("mcally").executes(context -> transfer(context.getSource(), false))));
    }

    public static String transferCommand(boolean nearestPlayer) {
        return "transfer __OPERATOR_HOST__ 25565 " + (nearestPlayer ? "@p" : "@s");
    }

    private static int transfer(CommandSourceStack source, boolean nearestPlayer) throws CommandSyntaxException {
        String command = transferCommand(nearestPlayer);
        var result = source.getServer().getCommands().getDispatcher().parse(command, source.withPermission(3));
        var parsed = result.getContext().build(command);
        if (result.getReader().canRead() || parsed.getCommand() == null) {
            throw CommandSyntaxException.BUILT_IN_EXCEPTIONS.dispatcherUnknownCommand().createWithContext(result.getReader());
        }
        return parsed.getCommand().run(parsed);
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/rc3-historical-compat
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/rc3-historical-compat/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
