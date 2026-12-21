package moe.motiquies.legacy;

import com.simibubi.create.AllBlockEntityTypes;
import com.simibubi.create.content.kinetics.drill.DrillRenderer;
import com.simibubi.create.content.kinetics.motor.CreativeMotorRenderer;
import com.simibubi.create.content.kinetics.saw.SawRenderer;
import dev.engine_room.flywheel.api.visualization.VisualizerRegistry;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

@EventBusSubscriber(modid = Legacy.ID, value = Dist.CLIENT)
public final class LegacyClient {
    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(Legacy.DRILLS.get(), DrillRenderer::new);
        event.registerBlockEntityRenderer(Legacy.SAWS.get(), SawRenderer::new);
        event.registerBlockEntityRenderer(Legacy.MOTORS.get(), CreativeMotorRenderer::new);
    }
    @SubscribeEvent
    public static void client(FMLClientSetupEvent event) {
        event.enqueueWork(() -> {
            VisualizerRegistry.setVisualizer(Legacy.DRILLS.get(), VisualizerRegistry.getVisualizer(AllBlockEntityTypes.DRILL.get()));
            VisualizerRegistry.setVisualizer(Legacy.SAWS.get(), VisualizerRegistry.getVisualizer(AllBlockEntityTypes.SAW.get()));
            VisualizerRegistry.setVisualizer(Legacy.MOTORS.get(), VisualizerRegistry.getVisualizer(AllBlockEntityTypes.MOTOR.get()));
        });
    }
}

/*
 * Motiquies Open Source component source: modules/rc4/dnd-legacy-core
 * Purpose, provenance and license terms: see modules/rc4/dnd-legacy-core/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
