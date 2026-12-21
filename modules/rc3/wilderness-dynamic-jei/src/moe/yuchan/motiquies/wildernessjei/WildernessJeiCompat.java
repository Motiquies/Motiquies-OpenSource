package moe.yuchan.motiquies.wildernessjei;

import com.google.gson.JsonObject;
import com.mojang.datafixers.util.Pair;
import com.mojang.serialization.JsonOps;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.ingredient.ICraftingGridHelper;
import mezz.jei.api.recipe.IFocusGroup;
import mezz.jei.api.recipe.category.extensions.vanilla.crafting.ICraftingCategoryExtension;
import mezz.jei.api.recipe.category.extensions.vanilla.crafting.IExtendableCraftingRecipeCategory;
import mezz.jei.api.registration.IVanillaCategoryExtensionRegistration;
import net.minecraft.client.Minecraft;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.effect.MobEffectUtil;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.maps.MapId;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

@JeiPlugin
public final class WildernessJeiCompat implements IModPlugin {
    private static final String WILDERNESS = "motiquies_wilderness";
    private static final String MOD_ID = "motiquies_wilderness_jei";

    @Mod(value = MOD_ID, dist = Dist.CLIENT)
    public static final class Loader {}

    @Override
    public ResourceLocation getPluginUid() {
        return ResourceLocation.fromNamespaceAndPath(MOD_ID, "dynamic_crafting");
    }

    @Override
    public void registerVanillaCategoryExtensions(IVanillaCategoryExtensionRegistration registration) {
        var crafting = registration.getCraftingCategory();
        register(crafting, "clone_explorer_map", new MapCopyDisplay());
        register(crafting, "two_mushroom_suspicious_stew", new StewDisplay());
    }

    private static void register(IExtendableCraftingRecipeCategory crafting, String serializer,
                                 ICraftingCategoryExtension<CraftingRecipe> display) {
        // A default decode exposes the exact registered class without a dependency on private recipe classes.
        BuiltInRegistries.RECIPE_SERIALIZER.getOptional(id(serializer)).flatMap(value ->
                value.codec().codec().parse(JsonOps.INSTANCE, new JsonObject()).result()).ifPresent(value -> {
            if (value instanceof CraftingRecipe recipe) crafting.addExtension(recipe.getClass(), display);
        });
    }

    private static ResourceLocation id(String key) {
        return ResourceLocation.fromNamespaceAndPath(WILDERNESS, key);
    }

    private static final class MapCopyDisplay implements ICraftingCategoryExtension<CraftingRecipe> {
        @Override
        public int getWidth(RecipeHolder<CraftingRecipe> recipe) { return 3; }

        @Override
        public int getHeight(RecipeHolder<CraftingRecipe> recipe) { return 3; }

        @Override
        public void setRecipe(RecipeHolder<CraftingRecipe> recipe, IRecipeLayoutBuilder layout,
                              ICraftingGridHelper grid, IFocusGroup focuses) {
            var level = Minecraft.getInstance().level;
            if (level == null) return;
            List<ItemStack> originals = new ArrayList<>();
            List<ItemStack> copies = new ArrayList<>();
            for (var entry : BuiltInRegistries.ITEM.entrySet().stream().filter(entry -> entry.getValue() instanceof MapItem
                    && entry.getKey().location().getNamespace().equals(WILDERNESS))
                    .sorted(Comparator.comparing(entry -> entry.getKey().location())).toList()) {
                var source = entry.getValue().getDefaultInstance();
                source.set(DataComponents.MAP_ID, new MapId(0));
                var input = CraftingInput.of(3, 3, List.of(source, new ItemStack(Items.MAP), ItemStack.EMPTY,
                        ItemStack.EMPTY, ItemStack.EMPTY, ItemStack.EMPTY, ItemStack.EMPTY, ItemStack.EMPTY, ItemStack.EMPTY));
                if (!recipe.value().matches(input, level)) continue;
                var output = recipe.value().assemble(input, level.registryAccess());
                // The sample identifier was needed for matching, but the player supplies the real map and its data.
                source.remove(DataComponents.MAP_ID);
                output.remove(DataComponents.MAP_ID);
                originals.add(source);
                copies.add(output);
            }
            if (originals.isEmpty()) return;
            var inputs = grid.createAndSetNamedInputs(layout, List.of(Pair.of("original", originals),
                    Pair.of("blank", List.of(new ItemStack(Items.MAP)))), 3, 3);
            var output = grid.createAndSetOutputs(layout, copies).setSlotName("copies");
            inputs.getFirst().addRichTooltipCallback((slot, text) -> text.add(Component.translatable("motiquies_wilderness_jei.maps.source")));
            output.addRichTooltipCallback((slot, text) -> {
                text.add(Component.translatable("motiquies_wilderness_jei.maps.retained"));
                text.add(Component.translatable("motiquies_wilderness_jei.maps.quantity"));
            });
            layout.createFocusLink(inputs.getFirst(), output);
            layout.setShapeless();
        }
    }

    private static final class StewDisplay implements ICraftingCategoryExtension<CraftingRecipe> {
        @Override
        public int getWidth(RecipeHolder<CraftingRecipe> recipe) { return 2; }

        @Override
        public int getHeight(RecipeHolder<CraftingRecipe> recipe) { return 2; }

        @Override
        public void setRecipe(RecipeHolder<CraftingRecipe> recipe, IRecipeLayoutBuilder layout,
                              ICraftingGridHelper grid, IFocusGroup focuses) {
            var level = Minecraft.getInstance().level;
            if (level == null) return;
            var rows = stewExamples(level, recipe.value());
            if (rows.isEmpty()) return;
            var ingredients = grid.createAndSetNamedInputs(layout, List.of(
                    Pair.of("first_mushroom", rows.stream().map(StewExample::first).toList()),
                    Pair.of("second_mushroom", rows.stream().map(StewExample::second).toList()),
                    Pair.of("flower", rows.stream().map(StewExample::flower).toList()),
                    Pair.of("bowl", List.of(new ItemStack(Items.BOWL)))), 2, 2);
            var output = grid.createAndSetOutputs(layout, rows.stream().map(StewExample::output).toList()).setSlotName("stew");
            output.addRichTooltipCallback((slot, tooltip) -> {
                tooltip.add(Component.translatable("motiquies_wilderness_jei.stew.flower"));
                slot.getDisplayedItemStack().map(stack -> stack.get(DataComponents.SUSPICIOUS_STEW_EFFECTS)).ifPresent(effects -> {
                    for (var effect : effects.effects()) {
                        tooltip.add(Component.translatable("potion.withDuration", effect.effect().value().getDisplayName(),
                                MobEffectUtil.formatDuration(effect.createEffectInstance(), 1.0F, level.tickRateManager().tickrate())));
                    }
                });
            });
            // The helper places the second row of a 2x2 recipe at positions 3 and 4 in its 3x3 grid.
            layout.createFocusLink(ingredients.get(0), ingredients.get(1), ingredients.get(3), output);
            layout.setShapeless();
        }

        private static List<StewExample> stewExamples(Level level, CraftingRecipe recipe) {
            List<Item> mushrooms = new ArrayList<>(List.of(Items.BROWN_MUSHROOM, Items.RED_MUSHROOM));
            BuiltInRegistries.ITEM.getOptional(id("shelf_mushroom")).ifPresent(mushrooms::add);
            var flowers = BuiltInRegistries.ITEM.getTag(ItemTags.SMALL_FLOWERS).stream().flatMap(HolderSet.Named::stream)
                    .map(Holder::value).sorted(Comparator.comparing(BuiltInRegistries.ITEM::getKey)).toList();
            List<StewExample> rows = new ArrayList<>();
            for (Item flowerItem : flowers) {
                for (int first = 0; first < mushrooms.size(); first++) {
                    for (int second = first; second < mushrooms.size(); second++) {
                        var left = new ItemStack(mushrooms.get(first));
                        var right = new ItemStack(mushrooms.get(second));
                        var flower = new ItemStack(flowerItem);
                        var input = CraftingInput.of(2, 2, List.of(left, right, flower, new ItemStack(Items.BOWL)));
                        if (recipe.matches(input, level)) rows.add(new StewExample(left, right, flower, recipe.assemble(input, level.registryAccess())));
                    }
                }
            }
            return rows;
        }
    }

    private record StewExample(ItemStack first, ItemStack second, ItemStack flower, ItemStack output) {}
}

/*
 * Motiquies Open Source component source: modules/rc3/wilderness-dynamic-jei
 * Purpose, provenance and license terms: see modules/rc3/wilderness-dynamic-jei/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
