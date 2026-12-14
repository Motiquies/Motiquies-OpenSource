package moe.yuchan.motiquies.wilderness.compat.terra;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.biome.Climate;
import moe.yuchan.motiquies.wilderness.MotiquiesWilderness;
import org.spongepowered.asm.mixin.Dynamic;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import terrablender.worldgen.IExtendedParameterList;

@Mixin(value = Climate.ParameterList.class, priority = 900, remap = false)
abstract class ForestClimateFallback<T> {
    @Unique private static final ResourceLocation WILDERNESS_REGION = ResourceLocation.fromNamespaceAndPath(
            MotiquiesWilderness.MOD_ID, "cool_woodlands");
    @Unique private static final ResourceLocation DAPPLED_FOREST = ResourceLocation.fromNamespaceAndPath(
            MotiquiesWilderness.MOD_ID, "dappled_forest");

    @Shadow
    public abstract T findValue(Climate.TargetPoint target);

    @Dynamic("TerraBlender adds this method to Climate.ParameterList")
    @ModifyReturnValue(method = "findValuePositional", at = @At("RETURN"), require = 1)
    private T wilderness$preserveExistingClimate(T chosen, Climate.TargetPoint target, int x, int y, int z) {
        if (!(chosen instanceof Holder<?> biome) || !biome.is(DAPPLED_FOREST)) {
            return chosen;
        }
        // In a custom climate map this nearest vanilla TAIGA point may be assigned to a different biome.
        var overlay = (IExtendedParameterList<?>) (Object) this;
        if (!overlay.isInitialized()
                || !overlay.getRegion(overlay.getUniqueness(x, y, z)).getName().equals(WILDERNESS_REGION)) {
            return chosen;
        }
        T original = findValue(target);
        return original instanceof Holder<?> base && base.is(Biomes.TAIGA.location()) ? chosen : original;
    }
}
