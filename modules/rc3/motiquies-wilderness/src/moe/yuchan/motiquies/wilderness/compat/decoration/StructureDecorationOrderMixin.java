package moe.yuchan.motiquies.wilderness.compat.decoration;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import moe.yuchan.motiquies.wilderness.MotiquiesWilderness;
import net.minecraft.core.Registry;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.Structure;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(value = ChunkGenerator.class, remap = false)
abstract class StructureDecorationOrderMixin {
    @Unique
    private volatile Map.Entry<Registry<Structure>, List<Structure>> wilderness$structureDecorationOrder;

    @WrapOperation(method = "applyBiomeDecoration", at = @At(value = "INVOKE", target =
            "Lnet/minecraft/core/Registry;stream()Ljava/util/stream/Stream;"), require = 1)
    private Stream<Structure> wilderness$keepExistingStructureSeeds(Registry<Structure> registry,
                                                                   Operation<Stream<Structure>> original) {
        var cached = wilderness$structureDecorationOrder;
        if (cached == null || cached.getKey() != registry) {
            List<Structure> existing = new ArrayList<>();
            List<Structure> camps = new ArrayList<>();
            original.call(registry).forEachOrdered(structure -> {
                var id = registry.getKey(structure);
                if (id != null && id.getNamespace().equals(MotiquiesWilderness.MOD_ID)
                        && id.getPath().startsWith("abandoned_camp_")) {
                    camps.add(structure);
                } else {
                    existing.add(structure);
                }
            });
            // The decoration pass uses each structure's index within its step as part of the random seed.
            // Frozen registries stay valid for this generator, including across concurrent chunk generation.
            existing.addAll(camps);
            cached = Map.entry(registry, List.copyOf(existing));
            wilderness$structureDecorationOrder = cached;
        }
        return cached.getValue().stream();
    }
}
