package moe.yuchan.motiquies.pottery;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.MapLike;
import com.mojang.serialization.RecordBuilder;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.HolderSet;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.resources.HolderSetCodec;
import net.minecraft.util.ExtraCodecs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.DecoratedPotRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.PotDecorations;

import java.util.stream.Stream;

public final class FacetedPotRecipe extends DecoratedPotRecipe {
    private static final Codec<HolderSet<Item>> INGREDIENT = ExtraCodecs.nonEmptyHolderSet(
            HolderSetCodec.create(Registries.ITEM, ItemStack.ITEM_NON_AIR_CODEC, false));
    static final MapCodec<FacetedPotRecipe> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            INGREDIENT.fieldOf("back").forGetter(recipe -> recipe.back),
            INGREDIENT.fieldOf("left").forGetter(recipe -> recipe.left),
            INGREDIENT.fieldOf("right").forGetter(recipe -> recipe.right),
            INGREDIENT.fieldOf("front").forGetter(recipe -> recipe.front),
            ItemStack.STRICT_CODEC.fieldOf("result").forGetter(recipe -> recipe.result)
    ).apply(instance, FacetedPotRecipe::new));

    private static final StreamCodec<RegistryFriendlyByteBuf, HolderSet<Item>> INGREDIENT_STREAM =
            ByteBufCodecs.holderSet(Registries.ITEM);
    static final StreamCodec<RegistryFriendlyByteBuf, FacetedPotRecipe> STREAM_CODEC = StreamCodec.composite(
            INGREDIENT_STREAM, recipe -> recipe.back,
            INGREDIENT_STREAM, recipe -> recipe.left,
            INGREDIENT_STREAM, recipe -> recipe.right,
            INGREDIENT_STREAM, recipe -> recipe.front,
            ItemStack.STREAM_CODEC, recipe -> recipe.result,
            FacetedPotRecipe::new);

    private final HolderSet<Item> back;
    private final HolderSet<Item> left;
    private final HolderSet<Item> right;
    private final HolderSet<Item> front;
    private final ItemStack result;

    private FacetedPotRecipe(HolderSet<Item> back, HolderSet<Item> left, HolderSet<Item> right,
                             HolderSet<Item> front, ItemStack result) {
        super(CraftingBookCategory.MISC);
        this.back = back;
        this.left = left;
        this.right = right;
        this.front = front;
        this.result = result;
    }

    public static MapCodec<DecoratedPotRecipe> readBothForms(MapCodec<DecoratedPotRecipe> legacy) {
        return new MapCodec<>() {
            @Override
            public <T> DataResult<DecoratedPotRecipe> decode(DynamicOps<T> ops, MapLike<T> input) {
                boolean directional = CODEC.keys(ops).anyMatch(key -> input.get(key) != null);
                return directional ? CODEC.decode(ops, input).map(recipe -> recipe) : legacy.decode(ops, input);
            }

            @Override
            public <T> RecordBuilder<T> encode(DecoratedPotRecipe input, DynamicOps<T> ops, RecordBuilder<T> output) {
                return input instanceof FacetedPotRecipe directional
                        ? CODEC.encode(directional, ops, output) : legacy.encode(input, ops, output);
            }

            @Override
            public <T> Stream<T> keys(DynamicOps<T> ops) {
                return Stream.concat(legacy.keys(ops), CODEC.keys(ops)).distinct();
            }
        };
    }

    @Override
    public boolean matches(CraftingInput input, Level level) {
        return input.width() == 3 && input.height() == 3 && input.ingredientCount() == 4
                && input.getItem(1).is(back) && input.getItem(3).is(left)
                && input.getItem(5).is(right) && input.getItem(7).is(front);
    }

    @Override
    public ItemStack assemble(CraftingInput input, HolderLookup.Provider registries) {
        var crafted = result.copy();
        crafted.set(DataComponents.POT_DECORATIONS, new PotDecorations(input.getItem(1).getItem(),
                input.getItem(3).getItem(), input.getItem(5).getItem(), input.getItem(7).getItem()));
        SherdComponents.preserve(input, registries, crafted);
        return crafted;
    }

    @Override
    public ItemStack getResultItem(HolderLookup.Provider registries) {
        return result.copy();
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return PotteryCompat.FACETED.get();
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/pottery
 * Purpose, provenance and license terms: see modules/rc3/pottery/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
