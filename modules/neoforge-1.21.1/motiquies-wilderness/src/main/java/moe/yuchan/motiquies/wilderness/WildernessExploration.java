package moe.yuchan.motiquies.wilderness;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.SimpleCraftingRecipeSerializer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.functions.LootItemConditionalFunction;
import net.minecraft.world.level.storage.loot.functions.LootItemFunctionType;
import net.minecraft.world.level.storage.loot.parameters.LootContextParam;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.List;
import java.util.Set;

import static moe.yuchan.motiquies.wilderness.MotiquiesWilderness.MOD_ID;

final class WildernessExploration {
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD_ID);
    private static final DeferredRegister<LootItemFunctionType<?>> LOOT_FUNCTIONS =
            DeferredRegister.create(Registries.LOOT_FUNCTION_TYPE, MOD_ID);
    private static final DeferredRegister<RecipeSerializer<?>> RECIPE_SERIALIZERS =
            DeferredRegister.create(Registries.RECIPE_SERIALIZER, MOD_ID);
    private static final List<String> MAPS = List.of(
            "abandoned_camp", "ancient_city", "trial_chambers", "mineshaft", "desert_pyramid",
            "jungle_pyramid", "ocean_ruin_warm", "mansion", "monument", "swamp_hut", "village_desert",
            "village_plains", "village_savanna", "village_snowy", "village_taiga", "buried_treasure");
    private static final DeferredHolder<LootItemFunctionType<?>, LootItemFunctionType<SetExplorerKind>>
            EXPLORER_MAP_KIND = LOOT_FUNCTIONS.register("explorer_map_kind", () -> new LootItemFunctionType<>(SetExplorerKind.CODEC));
    private static final DeferredHolder<LootItemFunctionType<?>, LootItemFunctionType<QueueExplorerMap>>
            QUEUE_EXPLORER_MAP = LOOT_FUNCTIONS.register("queue_explorer_map", () -> new LootItemFunctionType<>(QueueExplorerMap.CODEC));
    private static final DeferredHolder<RecipeSerializer<?>, SimpleCraftingRecipeSerializer<CloneExplorerMap>>
            CLONE_EXPLORER_MAP = RECIPE_SERIALIZERS.register("clone_explorer_map", () -> new SimpleCraftingRecipeSerializer<>(CloneExplorerMap::new));

    static void register(IEventBus bus) {
        CampStructure.register(bus);
        ExplorerMapQueue.register();
        for (String map : MAPS) {
            ITEMS.register(map + "_map", () -> new ExplorerMap(new Item.Properties()));
        }
        ITEMS.register(bus);
        LOOT_FUNCTIONS.register(bus);
        RECIPE_SERIALIZERS.register(bus);
    }

    private static final class ExplorerMap extends MapItem {
        ExplorerMap(Item.Properties properties) {
            super(properties);
        }

        @Override
        public void inventoryTick(ItemStack stack, Level level, Entity entity, int slot, boolean selected) {
            if (level instanceof ServerLevel serverLevel && ExplorerMapQueue.isPending(stack)) {
                ExplorerMapQueue.resolve(stack, serverLevel);
            }
            super.inventoryTick(stack, level, entity, slot, selected);
        }

        @Override
        public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flags) {
            super.appendHoverText(stack, context, lines, flags);
            ExplorerMapQueue.appendState(stack, lines);
        }
    }

    private static final class QueueExplorerMap extends LootItemConditionalFunction {
        private static final MapCodec<QueueExplorerMap> CODEC = RecordCodecBuilder.mapCodec(instance ->
                commonFields(instance).and(instance.group(
                        ResourceLocation.CODEC.fieldOf("destination").forGetter(function -> function.destination),
                        ResourceLocation.CODEC.fieldOf("decoration").forGetter(function -> function.decoration),
                        Codec.intRange(0, 4).optionalFieldOf("zoom", 2).forGetter(function -> function.zoom),
                        Codec.intRange(0, 12).optionalFieldOf("search_radius", 12).forGetter(function -> function.radius),
                        BuiltInRegistries.ITEM.byNameCodec().fieldOf("item").forGetter(function -> function.item)
                )).apply(instance, QueueExplorerMap::new));

        private final ResourceLocation destination;
        private final ResourceLocation decoration;
        private final int zoom;
        private final int radius;
        private final Item item;

        QueueExplorerMap(List<LootItemCondition> conditions, ResourceLocation destination, ResourceLocation decoration,
                         int zoom, int radius, Item item) {
            super(conditions);
            this.destination = destination;
            this.decoration = decoration;
            this.zoom = zoom;
            this.radius = radius;
            this.item = item;
        }

        @Override
        public LootItemFunctionType<QueueExplorerMap> getType() {
            return QUEUE_EXPLORER_MAP.get();
        }

        @Override
        public Set<LootContextParam<?>> getReferencedContextParams() {
            return Set.of(LootContextParams.ORIGIN);
        }

        @Override
        protected ItemStack run(ItemStack stack, LootContext context) {
            var origin = context.getParamOrNull(LootContextParams.ORIGIN);
            if (origin == null || !(item instanceof ExplorerMap) || !stack.is(Items.MAP)) {
                return stack;
            }
            ItemStack pending = stack.transmuteCopy(item, 1);
            ExplorerMapQueue.prepare(pending, context.getLevel(), BlockPos.containing(origin), destination,
                    decoration, (byte) zoom, radius);
            return pending;
        }
    }

    private static final class SetExplorerKind extends LootItemConditionalFunction {
        private static final MapCodec<SetExplorerKind> CODEC = RecordCodecBuilder.mapCodec(instance ->
                commonFields(instance).and(BuiltInRegistries.ITEM.byNameCodec().fieldOf("item")
                        .forGetter(function -> function.item)).apply(instance, SetExplorerKind::new));

        private final Item item;

        SetExplorerKind(List<LootItemCondition> conditions, Item item) {
            super(conditions);
            this.item = item;
        }

        @Override
        public LootItemFunctionType<SetExplorerKind> getType() {
            return EXPLORER_MAP_KIND.get();
        }

        @Override
        protected ItemStack run(ItemStack stack, LootContext context) {
            // The inherited search function returns the original empty map if it finds no target.
            if (!stack.is(Items.FILLED_MAP) || !stack.has(DataComponents.MAP_ID) || !(item instanceof ExplorerMap)) {
                return stack;
            }
            return stack.transmuteCopy(item);
        }
    }

    private static final class CloneExplorerMap extends CustomRecipe {
        CloneExplorerMap(CraftingBookCategory category) {
            super(category);
        }

        @Override
        public boolean matches(CraftingInput input, Level level) {
            return !makeCopies(input).isEmpty();
        }

        @Override
        public ItemStack assemble(CraftingInput input, HolderLookup.Provider registries) {
            return makeCopies(input);
        }

        private ItemStack makeCopies(CraftingInput input) {
            ItemStack original = ItemStack.EMPTY;
            int blanks = 0;
            for (int slot = 0; slot < input.size(); slot++) {
                ItemStack stack = input.getItem(slot);
                if (stack.getItem() instanceof ExplorerMap && stack.has(DataComponents.MAP_ID) && original.isEmpty()) {
                    original = stack;
                } else if (stack.is(Items.MAP)) {
                    blanks++;
                } else if (!stack.isEmpty()) {
                    return ItemStack.EMPTY;
                }
            }
            return blanks > 0 && !original.isEmpty() ? original.copyWithCount(blanks + 1) : ItemStack.EMPTY;
        }

        @Override
        public boolean canCraftInDimensions(int width, int height) {
            return width >= 3 && height >= 3;
        }

        @Override
        public RecipeSerializer<?> getSerializer() {
            return CLONE_EXPLORER_MAP.get();
        }
    }

    private WildernessExploration() {}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
