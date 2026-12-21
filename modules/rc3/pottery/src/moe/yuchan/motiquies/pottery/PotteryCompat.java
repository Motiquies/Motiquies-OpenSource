package moe.yuchan.motiquies.pottery;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.registries.Registries;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.DataPackRegistryEvent;

import java.util.function.Supplier;

@Mod("motiquies_pottery_compat")
public final class PotteryCompat {
    private static final DeferredRegister<RecipeSerializer<?>> SERIALIZERS =
            DeferredRegister.create(Registries.RECIPE_SERIALIZER, "motiquies_pottery_compat");
    private static final DeferredRegister<DataComponentType<?>> ITEM_COMPONENTS =
            DeferredRegister.create(Registries.DATA_COMPONENT_TYPE, "minecraft");
    static {
        ITEM_COMPONENTS.register("provides_pottery_pattern", () -> DataComponentType.<ResourceLocation>builder()
                .persistent(ResourceLocation.CODEC).networkSynchronized(ResourceLocation.STREAM_CODEC).build());
    }
    static final Supplier<RecipeSerializer<FacetedPotRecipe>> FACETED =
            SERIALIZERS.register("directional_pot", DirectionalSerializer::new);

    public PotteryCompat(IEventBus bus) {
        SERIALIZERS.register(bus);
        ITEM_COMPONENTS.register(bus);
        bus.addListener(PotteryCompat::registerPatterns);
    }

    private static void registerPatterns(DataPackRegistryEvent.NewRegistry event) {
        event.dataPackRegistry(PotteryPattern.REGISTRY, PotteryPattern.CODEC, PotteryPattern.CODEC);
    }

    private static final class DirectionalSerializer implements RecipeSerializer<FacetedPotRecipe> {
        @Override
        public MapCodec<FacetedPotRecipe> codec() {
            return FacetedPotRecipe.CODEC;
        }

        @Override
        public StreamCodec<RegistryFriendlyByteBuf, FacetedPotRecipe> streamCodec() {
            return FacetedPotRecipe.STREAM_CODEC;
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/pottery
 * Purpose, provenance and license terms: see modules/rc3/pottery/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
