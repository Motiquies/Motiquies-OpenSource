package moe.yuchan.motiquies.wilderness;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.CherryParticle;
import net.minecraft.client.particle.SpriteSet;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

@EventBusSubscriber(modid = MotiquiesWilderness.MOD_ID, value = Dist.CLIENT)
public final class WildernessLeafParticles extends CherryParticle {
    private WildernessLeafParticles(ClientLevel level, double x, double y, double z, SpriteSet sprites) {
        super(level, x, y, z, sprites);
    }

    @SubscribeEvent
    public static void register(RegisterParticleProvidersEvent event) {
        for (String color : new String[]{"red", "orange", "yellow"}) {
            event.registerSpriteSet(WildernessNature.poplarLeafParticle(color), sprites ->
                    (effect, level, x, y, z, vx, vy, vz) -> new WildernessLeafParticles(level, x, y, z, sprites));
        }
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
