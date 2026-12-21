package moe.yuchan.motiquies.wilderness;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.EnumMap;
import java.util.Map;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

@EventBusSubscriber(modid = MotiquiesWilderness.MOD_ID, value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
public final class WildernessCushionRenderer extends EntityRenderer<WildernessCushions.Cushion> {
    private final ItemRenderer items;
    private final Map<DyeColor, ItemStack> models = new EnumMap<>(DyeColor.class);

    private WildernessCushionRenderer(EntityRendererProvider.Context context) {
        super(context);
        items = context.getItemRenderer();
        for (DyeColor color : DyeColor.values()) {
            models.put(color, new ItemStack(WildernessCushions.item(color)));
        }
        shadowRadius = 0;
    }

    @SubscribeEvent
    public static void register(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(WildernessCushions.CUSHION.get(), WildernessCushionRenderer::new);
    }

    @Override
    public void render(WildernessCushions.Cushion cushion, float yaw, float ticks, PoseStack pose,
                       MultiBufferSource buffers, int light) {
        pose.pushPose();
        pose.translate(0, 0.5, 0);
        items.renderStatic(models.get(cushion.color()), ItemDisplayContext.GROUND,
                light, OverlayTexture.NO_OVERLAY, pose, buffers, cushion.level(), cushion.getId());
        pose.popPose();
    }

    @Override
    public ResourceLocation getTextureLocation(WildernessCushions.Cushion cushion) {
        return ResourceLocation.withDefaultNamespace("textures/atlas/blocks.png");
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
