package moe.yuchan.motiquies.pottery.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.blaze3d.vertex.PoseStack;
import moe.yuchan.motiquies.pottery.PotteryPattern;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.blockentity.DecoratedPotRenderer;
import net.minecraft.client.resources.model.Material;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.entity.DecoratedPotBlockEntity;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(DecoratedPotRenderer.class)
abstract class PotteryPatternRendererMixin {
    @Shadow @Final private ModelPart backSide;
    @Shadow @Final private ModelPart leftSide;
    @Shadow @Final private ModelPart rightSide;

    @WrapOperation(method = "render(Lnet/minecraft/world/level/block/entity/DecoratedPotBlockEntity;FLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;II)V",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/blockentity/DecoratedPotRenderer;renderSide(Lnet/minecraft/client/model/geom/ModelPart;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;IILnet/minecraft/client/resources/model/Material;)V"))
    private void motiquies$renderRegisteredPattern(DecoratedPotRenderer renderer, ModelPart part, PoseStack pose,
                                                  MultiBufferSource buffers, int light, int overlay, Material vanilla,
                                                  Operation<Void> original, DecoratedPotBlockEntity pot) {
        Material material = vanilla;
        var ids = ((PotteryPattern.Display) pot).motiquies$renderPatterns();
        if (ids != null) {
            String side = part == backSide ? "back" : part == leftSide ? "left" : part == rightSide ? "right" : "front";
            var id = ResourceLocation.tryParse(ids.getString(side));
            if (id != null && ids.contains(side)) material = motiquies$resolve(pot, id, vanilla);
        }
        original.call(renderer, part, pose, buffers, light, overlay, material);
    }

    @Unique
    private static Material motiquies$resolve(DecoratedPotBlockEntity pot, ResourceLocation id, Material vanilla) {
        var client = Minecraft.getInstance();
        var level = pot.getLevel() != null ? pot.getLevel() : client.level;
        var pattern = level == null ? null : level.registryAccess().registry(PotteryPattern.REGISTRY)
                .map(registry -> registry.get(id)).orElse(null);
        var builtin = pattern == null ? BuiltInRegistries.DECORATED_POT_PATTERN.get(id) : null;
        var asset = pattern != null ? pattern.asset() : builtin == null ? null : builtin.assetId();
        if (asset == null) return vanilla;
        var texture = asset.withPrefix("entity/decorated_pot/");
        var sprite = client.getModelManager().getAtlas(Sheets.DECORATED_POT_SHEET).getSprite(texture);
        return sprite.contents().name().equals(texture) ? new Material(Sheets.DECORATED_POT_SHEET, texture) : vanilla;
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/pottery
 * Purpose, provenance and license terms: see modules/rc3/pottery/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
