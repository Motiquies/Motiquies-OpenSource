package moe.yuchan.motiquies.wilderness;

import java.util.Optional;
import java.util.function.Supplier;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.HangingSignItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SignItem;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ButtonBlock;
import net.minecraft.world.level.block.CeilingHangingSignBlock;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.FireBlock;
import net.minecraft.world.level.block.PressurePlateBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.StandingSignBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.WallHangingSignBlock;
import net.minecraft.world.level.block.WallSignBlock;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.grower.TreeGrower;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.WoodType;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.common.ItemAbility;
import net.neoforged.neoforge.event.BlockEntityTypeAddBlocksEvent;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.furnace.FurnaceFuelBurnTimeEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

final class WildernessBuilding {
    private static final String MOD = MotiquiesWilderness.MOD_ID;
    private static final ResourceLocation BUILDING_TAB = ResourceLocation.withDefaultNamespace("building_blocks");
    private static final TagKey<Item> WOOL_SHAPES = TagKey.create(Registries.ITEM,
            ResourceLocation.fromNamespaceAndPath(MOD, "wool_shapes"));
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MOD);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD);

    static void register(IEventBus modBus) {
        for (DyeColor color : DyeColor.values()) {
            addShapes(color.getName() + "_wool");
            addShapes(color.getName() + "_concrete");
        }

        DeferredBlock<Block> strippedLog = add("stripped_poplar_log",
                () -> new RotatedPillarBlock(poplarProperties(Blocks.STRIPPED_BIRCH_LOG)));
        DeferredBlock<Block> strippedWood = add("stripped_poplar_wood",
                () -> new RotatedPillarBlock(poplarProperties(Blocks.STRIPPED_BIRCH_WOOD)));
        add("poplar_log", () -> new PoplarPillar(poplarProperties(Blocks.BIRCH_LOG), strippedLog));
        add("poplar_wood", () -> new PoplarPillar(poplarProperties(Blocks.BIRCH_WOOD), strippedWood));
        DeferredBlock<Block> planks = add("poplar_planks", () -> new Block(poplarProperties(Blocks.BIRCH_PLANKS)));
        add("poplar_stairs", () -> new BuiltStairs(planks.get().defaultBlockState(), poplarProperties(Blocks.BIRCH_STAIRS)));
        add("poplar_slab", () -> new SlabBlock(poplarProperties(Blocks.BIRCH_SLAB)));
        add("poplar_fence", () -> new FenceBlock(poplarProperties(Blocks.BIRCH_FENCE)));
        add("poplar_fence_gate", () -> new FenceGateBlock(WoodType.BIRCH, poplarProperties(Blocks.BIRCH_FENCE_GATE)));
        add("poplar_door", () -> new DoorBlock(BlockSetType.BIRCH, poplarProperties(Blocks.BIRCH_DOOR)));
        add("poplar_trapdoor", () -> new TrapDoorBlock(BlockSetType.BIRCH, poplarProperties(Blocks.BIRCH_TRAPDOOR)));
        add("poplar_button", () -> new PoplarButton(poplarProperties(Blocks.BIRCH_BUTTON)));
        add("poplar_pressure_plate", () -> new PoplarPressurePlate(poplarProperties(Blocks.BIRCH_PRESSURE_PLATE)));
        add("red_poplar_leaves", () -> new PoplarLeaves(Properties.ofLegacyCopy(Blocks.BIRCH_LEAVES).mapColor(MapColor.COLOR_RED), "red"));
        add("orange_poplar_leaves", () -> new PoplarLeaves(Properties.ofLegacyCopy(Blocks.BIRCH_LEAVES).mapColor(MapColor.COLOR_ORANGE), "orange"));
        add("yellow_poplar_leaves", () -> new PoplarLeaves(Properties.ofLegacyCopy(Blocks.BIRCH_LEAVES).mapColor(MapColor.COLOR_YELLOW), "yellow"));
        add("poplar_sapling", () -> new SaplingBlock(poplarGrower(), Properties.ofLegacyCopy(Blocks.BIRCH_SAPLING)));
        addSigns(modBus);

        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        modBus.addListener(WildernessBuilding::addCreativeItems);
        modBus.addListener(WildernessBuilding::registerFlammableShapes);
        NeoForge.EVENT_BUS.addListener(WildernessBuilding::woolFuel);
    }

    private static void addCreativeItems(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey().location().equals(BUILDING_TAB)) {
            ITEMS.getEntries().forEach(entry -> event.accept(entry.get()));
        }
    }

    private static void registerFlammableShapes(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> {
            FireBlock fire = (FireBlock) Blocks.FIRE;
            for (DyeColor color : DyeColor.values()) {
                fire.setFlammable(ownBlock(color.getName() + "_wool_stairs"), 30, 60);
                fire.setFlammable(ownBlock(color.getName() + "_wool_slab"), 30, 60);
            }
            for (String suffix : java.util.List.of("planks", "stairs", "slab", "fence", "fence_gate")) {
                fire.setFlammable(ownBlock("poplar_" + suffix), 5, 20);
            }
            for (String log : java.util.List.of("poplar_log", "poplar_wood", "stripped_poplar_log", "stripped_poplar_wood")) {
                fire.setFlammable(ownBlock(log), 5, 5);
            }
            for (String color : java.util.List.of("red", "orange", "yellow")) {
                fire.setFlammable(ownBlock(color + "_poplar_leaves"), 30, 60);
            }
        });
    }

    private static void woolFuel(FurnaceFuelBurnTimeEvent event) {
        if (event.getItemStack().is(WOOL_SHAPES) && event.getBurnTime() == 0) {
            event.setBurnTime(100);
        }
    }

    private static void addSigns(IEventBus bus) {
        var standing = BLOCKS.register("poplar_sign",
                () -> new StandingSignBlock(WoodType.BIRCH, poplarProperties(Blocks.BIRCH_SIGN)));
        var wall = BLOCKS.register("poplar_wall_sign",
                () -> new WallSignBlock(WoodType.BIRCH, poplarProperties(Blocks.BIRCH_WALL_SIGN)));
        var hanging = BLOCKS.register("poplar_hanging_sign",
                () -> new CeilingHangingSignBlock(WoodType.BIRCH, poplarProperties(Blocks.BIRCH_HANGING_SIGN)));
        var hangingWall = BLOCKS.register("poplar_wall_hanging_sign",
                () -> new WallHangingSignBlock(WoodType.BIRCH, poplarProperties(Blocks.BIRCH_WALL_HANGING_SIGN)));
        ITEMS.register("poplar_sign", () -> new SignItem(new Item.Properties().stacksTo(16), standing.get(), wall.get()));
        ITEMS.register("poplar_hanging_sign", () -> new HangingSignItem(hanging.get(), hangingWall.get(),
                new Item.Properties().stacksTo(16)));
        bus.addListener(BlockEntityTypeAddBlocksEvent.class, event -> {
            event.modify(BlockEntityType.SIGN, standing.get(), wall.get());
            event.modify(BlockEntityType.HANGING_SIGN, hanging.get(), hangingWall.get());
        });
    }

    private static Block vanilla(String path) {
        return BuiltInRegistries.BLOCK.get(ResourceLocation.withDefaultNamespace(path));
    }

    static Block poplarPlanks() {
        return ownBlock("poplar_planks");
    }

    private static Block ownBlock(String path) {
        return BuiltInRegistries.BLOCK.get(ResourceLocation.fromNamespaceAndPath(MOD, path));
    }

    private static void addShapes(String material) {
        add(material + "_stairs", () -> {
            Block base = vanilla(material);
            return new BuiltStairs(base.defaultBlockState(), Properties.ofLegacyCopy(base));
        });
        add(material + "_slab", () -> new SlabBlock(Properties.ofLegacyCopy(vanilla(material))));
    }

    private static DeferredBlock<Block> add(String name, Supplier<Block> factory) {
        DeferredBlock<Block> block = BLOCKS.register(name, factory);
        ITEMS.registerSimpleBlockItem(name, block);
        return block;
    }

    private static Properties poplarProperties(Block vanillaAnalogue) {
        return Properties.ofLegacyCopy(vanillaAnalogue).mapColor(MapColor.COLOR_LIGHT_GRAY);
    }

    private static TreeGrower poplarGrower() {
        // The secondary choice handles 1/3 of growths. The flowers and non-flowers paths
        // choose the same pair so flowers around a sapling do not become a color selector.
        // TreeGrower itself provides two random branches. The primary feature below picks two colors.
        var primary = feature("mixed_poplar");
        var red = feature("red_poplar");
        return new TreeGrower("motiquies_poplar", 1.0F / 3.0F, Optional.empty(), Optional.empty(),
                Optional.of(primary), Optional.of(red), Optional.of(primary), Optional.of(red));
    }

    private static ResourceKey<ConfiguredFeature<?, ?>> feature(String path) {
        return ResourceKey.create(Registries.CONFIGURED_FEATURE, ResourceLocation.fromNamespaceAndPath(MOD, path));
    }

    private static final class BuiltStairs extends StairBlock {
        private BuiltStairs(BlockState base, Properties properties) {
            super(base, properties);
        }
    }

    private static final class PoplarButton extends ButtonBlock {
        private PoplarButton(Properties properties) {
            super(BlockSetType.BIRCH, 30, properties);
        }
    }

    private static final class PoplarPressurePlate extends PressurePlateBlock {
        private PoplarPressurePlate(Properties properties) {
            super(BlockSetType.BIRCH, properties);
        }
    }

    private static final class PoplarPillar extends RotatedPillarBlock {
        private final Supplier<Block> stripped;

        private PoplarPillar(Properties properties, Supplier<Block> stripped) {
            super(properties);
            this.stripped = stripped;
        }

        @Override
        public BlockState getToolModifiedState(BlockState state, UseOnContext context, ItemAbility action, boolean simulate) {
            if (action == ItemAbilities.AXE_STRIP && context.getItemInHand().canPerformAction(action)) {
                return stripped.get().defaultBlockState().setValue(AXIS, state.getValue(AXIS));
            }
            return super.getToolModifiedState(state, context, action, simulate);
        }
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
