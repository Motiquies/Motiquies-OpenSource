package moe.motiquies.spellguard;

import java.util.WeakHashMap;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;

/** The NeoForge damage event executes synchronously on the level thread. */
public final class SpellTicks {
    private SpellTicks() {}

    // No strong reference from a value to its player, no world data or persistent timers.
    private static final WeakHashMap<ServerPlayer, Long> byCaster = new WeakHashMap<>();

    public static long read(LivingDamageEvent.Post event) {
        if (!(event.getSource().getEntity() instanceof ServerPlayer player)) return Long.MIN_VALUE;
        return byCaster.getOrDefault(player, Long.MIN_VALUE);
    }

    public static void write(long tick, LivingDamageEvent.Post event) {
        if (event.getSource().getEntity() instanceof ServerPlayer player) byCaster.put(player, tick);
    }
}
