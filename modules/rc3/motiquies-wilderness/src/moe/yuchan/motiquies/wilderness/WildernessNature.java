package moe.yuchan.motiquies.wilderness;

import com.mojang.datafixers.util.Pair;
import com.mojang.serialization.MapCodec;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Supplier;
import moe.yuchan.motiquies.wilderness.compat.poplar.FoliagePlacerTypeAccess;
import moe.yuchan.motiquies.wilderness.compat.poplar.TrunkPlacerTypeAccess;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.SimpleCraftingRecipeSerializer;
import net.minecraft.world.item.crafting.SuspiciousStewRecipe;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacerType;
import net.minecraft.world.level.levelgen.feature.trunkplacers.TrunkPlacerType;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.village.WandererTradesEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;
import terrablender.api.ModifiedVanillaOverworldBuilder;
import terrablender.api.Region;
import terrablender.api.RegionType;
import terrablender.api.Regions;

final class WildernessNature {
    private static final String MOD = MotiquiesWilderness.MOD_ID;
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MOD);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD);
    private static final DeferredRegister<Feature<?>> FEATURES = DeferredRegister.create(Registries.FEATURE, MOD);
    private static final DeferredRegister<TrunkPlacerType<?>> TRUNK_PLACERS =
            DeferredRegister.create(Registries.TRUNK_PLACER_TYPE, MOD);
    private static final DeferredRegister<FoliagePlacerType<?>> FOLIAGE_PLACERS =
            DeferredRegister.create(Registries.FOLIAGE_PLACER_TYPE, MOD);
    static final Supplier<TrunkPlacerType<PoplarTrunk>> POPLAR_TRUNK =
            TRUNK_PLACERS.register("poplar", () -> TrunkPlacerTypeAccess.create(PoplarTrunk.CODEC));
    static final Supplier<FoliagePlacerType<PoplarCrown>> POPLAR_CROWN =
            FOLIAGE_PLACERS.register("poplar", () -> FoliagePlacerTypeAccess.create(PoplarCrown.CODEC));
    private static final DeferredRegister<RecipeSerializer<?>> RECIPE_TYPES = DeferredRegister.create(Registries.RECIPE_SERIALIZER, MOD);
    private static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MOD);
    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MOD);
    private static final ResourceLocation NATURAL_TAB = ResourceLocation.withDefaultNamespace("natural_blocks");
    private static final ResourceLocation POPLAR_LOG = id("poplar_log");
    private static final ResourceLocation POPLAR_SAPLING = id("poplar_sapling");
    private static final ResourceLocation LEAF_LITTER = ResourceLocation.withDefaultNamespace("leaf_litter");

    private static final DeferredBlock<RedShrub> RED_SHRUB = BLOCKS.register("red_shrub",
            () -> new RedShrub(Properties.ofLegacyCopy(Blocks.FERN)));
    private static final DeferredBlock<ShelfMushroom> SHELF = BLOCKS.register("shelf_mushroom",
            () -> new ShelfMushroom(Properties.ofLegacyCopy(Blocks.BROWN_MUSHROOM_BLOCK).noOcclusion()
                    .dynamicShape().instabreak().sound(SoundType.GRASS)));
    private static final Supplier<RecipeSerializer<?>> TWO_MUSHROOM_STEW = RECIPE_TYPES.register(
            "two_mushroom_suspicious_stew", () -> new SimpleCraftingRecipeSerializer<>(TwoMushroomStew::new));
    private static final Supplier<SimpleParticleType> RED_LEAVES = leafParticle("red");
    private static final Supplier<SimpleParticleType> ORANGE_LEAVES = leafParticle("orange");
    private static final Supplier<SimpleParticleType> YELLOW_LEAVES = leafParticle("yellow");
    private static final Supplier<SoundEvent> SHELF_BOUNCE = SOUNDS.register("block.shelf_mushroom.bounce",
            SoundEvent::createVariableRangeEvent);

    static void register(IEventBus modBus) {
        ITEMS.registerSimpleBlockItem(RED_SHRUB);
        ITEMS.registerSimpleBlockItem(SHELF);
        FEATURES.register("poplar_tree", DecoratedPoplar::new);
        FEATURES.register("fallen_poplar", FallenPoplar::new);
        FEATURES.register("forest_floor_details", ForestFloorDetails::new);
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        FEATURES.register(modBus);
        TRUNK_PLACERS.register(modBus);
        FOLIAGE_PLACERS.register(modBus);
        RECIPE_TYPES.register(modBus);
        PARTICLES.register(modBus);
        SOUNDS.register(modBus);
        modBus.addListener(WildernessNature::commonSetup);
        modBus.addListener(WildernessNature::addCreativeItems);
        NeoForge.EVENT_BUS.addListener(WildernessNature::addWandererTrades);
    }

    private static final class DecoratedPoplar extends Feature<TreeConfiguration> {
        private DecoratedPoplar() {
            super(TreeConfiguration.CODEC);
        }

        @Override
        public boolean place(FeaturePlaceContext<TreeConfiguration> context) {
            if (!Feature.TREE.place(context)) {
                return false;
            }
            if (context.random().nextFloat() < 0.4F) {
                var level = context.level();
                Block log = BuiltInRegistries.BLOCK.get(POPLAR_LOG);
                // Pick a reachable lower trunk face without touching leaves or preexisting neighboring blocks.
                int firstHeight = 1 + context.random().nextInt(4);
                for (int attempt = 0; attempt < 4; attempt++) {
                    BlockPos host = context.origin().above(1 + (firstHeight - 1 + attempt) % 4);
                    if (level.getBlockState(host).is(log) && tryAddShelf(level, context.random(), host)) {
                        break;
                    }
                }
            }
            return true;
        }
    }

    private static Supplier<SimpleParticleType> leafParticle(String color) {
        return PARTICLES.register(color + "_poplar_leaves", () -> new SimpleParticleType(false) {});
    }

    static SimpleParticleType poplarLeafParticle(String color) {
        return switch (color) {
            case "red" -> RED_LEAVES.get();
            case "orange" -> ORANGE_LEAVES.get();
            case "yellow" -> YELLOW_LEAVES.get();
            default -> throw new IllegalArgumentException("Unknown poplar color: " + color);
        };
    }

    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MOD, path);
    }

    private static void commonSetup(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> {
            if (ModList.get().isLoaded("terrablender")) {
                ForestRegion.registerRegion();
            }
        });
    }

    private static void addCreativeItems(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey().location().equals(NATURAL_TAB)) {
            event.accept(RED_SHRUB.get());
            event.accept(SHELF.get());
        }
    }

    private static void addWandererTrades(WandererTradesEvent event) {
        if (BuiltInRegistries.ITEM.containsKey(POPLAR_SAPLING)) {
            event.getGenericTrades().add((trader, random) -> new MerchantOffer(new ItemCost(Items.EMERALD, 5),
                    new ItemStack(BuiltInRegistries.ITEM.get(POPLAR_SAPLING)), 8, 1, 0.05F));
        }
        event.getGenericTrades().add((trader, random) -> new MerchantOffer(new ItemCost(Items.EMERALD),
                new ItemStack(SHELF.get(), 3), 12, 1, 0.05F));
        if (BuiltInRegistries.ITEM.containsKey(POPLAR_LOG)) {
            event.getRareTrades().add((trader, random) -> new MerchantOffer(new ItemCost(Items.EMERALD),
                    new ItemStack(BuiltInRegistries.ITEM.get(POPLAR_LOG), 8), 4, 1, 0.05F));
        }
    }

    private static final class ForestRegion extends Region {
        private static final ResourceKey<Biome> DAPPLED_FOREST = ResourceKey.create(Registries.BIOME, id("dappled_forest"));

        private ForestRegion() {
            super(id("cool_woodlands"), RegionType.OVERWORLD, 1);
        }

        private static void registerRegion() {
            Regions.register(new ForestRegion());
        }

        @Override
        public void addBiomes(Registry<Biome> registry,
                              Consumer<Pair<Climate.ParameterPoint, ResourceKey<Biome>>> mapper) {
            // Defer unrelated points to this dimension's actual parameter table, including datapack edits.
            for (var entry : new ModifiedVanillaOverworldBuilder().build()) {
                mapper.accept(entry.mapSecond(biome -> biome.equals(Biomes.TAIGA) ? DAPPLED_FOREST : DEFERRED_PLACEHOLDER));
            }
        }
    }

    private static final class RedShrub extends BushBlock implements BonemealableBlock {
        private static final MapCodec<RedShrub> CODEC = simpleCodec(RedShrub::new);
        private static final VoxelShape OUTLINE = box(2, 0, 2, 14, 11, 14);

        private RedShrub(Properties properties) {
            super(properties);
        }

        @Override
        protected MapCodec<RedShrub> codec() {
            return CODEC;
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            return OUTLINE;
        }

        @Override
        public boolean isValidBonemealTarget(LevelReader level, BlockPos pos, BlockState state) {
            for (Direction direction : Direction.Plane.HORIZONTAL) {
                if (canSpread(level, pos.relative(direction), state)) {
                    return true;
                }
            }
            return false;
        }

        private boolean canSpread(LevelReader level, BlockPos target, BlockState state) {
            return level.isEmptyBlock(target) && state.canSurvive(level, target);
        }

        @Override
        public boolean isBonemealSuccess(Level level, RandomSource random, BlockPos pos, BlockState state) {
            return true;
        }

        @Override
        public void performBonemeal(ServerLevel level, RandomSource random, BlockPos pos, BlockState state) {
            List<BlockPos> available = new ArrayList<>(4);
            for (Direction direction : Direction.Plane.HORIZONTAL) {
                BlockPos target = pos.relative(direction);
                if (canSpread(level, target, state)) {
                    available.add(target);
                }
            }
            if (!available.isEmpty()) {
                level.setBlockAndUpdate(available.get(random.nextInt(available.size())), state);
            }
        }
    }

    private static final class ShelfMushroom extends HorizontalDirectionalBlock implements BonemealableBlock {
        private static final MapCodec<ShelfMushroom> CODEC = simpleCodec(ShelfMushroom::new);
        private static final BooleanProperty LARGE = BooleanProperty.create("large");
        private static final VoxelShape[] SMALL_SHAPES = {
            box(5, 4, 10, 11, 8, 16), box(0, 4, 5, 6, 8, 11),
            box(5, 4, 0, 11, 8, 6), box(10, 4, 5, 16, 8, 11)
        };
        private static final VoxelShape[] LARGE_SHAPES = {
            box(2, 3, 6, 14, 10, 16), box(0, 3, 2, 10, 10, 14),
            box(2, 3, 0, 14, 10, 10), box(6, 3, 2, 16, 10, 14)
        };

        private ShelfMushroom(Properties properties) {
            super(properties);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(LARGE, false));
        }

        private BlockState at(Direction out, boolean large) {
            return defaultBlockState().setValue(FACING, out).setValue(LARGE, large);
        }

        @Override
        protected MapCodec<ShelfMushroom> codec() {
            return CODEC;
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            builder.add(FACING, LARGE);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext context) {
            Direction clicked = context.getClickedFace();
            if (clicked.getAxis().isHorizontal()) {
                BlockState candidate = at(clicked, false);
                if (candidate.canSurvive(context.getLevel(), context.getClickedPos())) {
                    return candidate;
                }
            }
            for (Direction support : context.getNearestLookingDirections()) {
                if (support.getAxis().isHorizontal()) {
                    BlockState candidate = at(support.getOpposite(), false);
                    if (candidate.canSurvive(context.getLevel(), context.getClickedPos())) {
                        return candidate;
                    }
                }
            }
            return null;
        }

        @Override
        protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
            Direction facing = state.getValue(FACING);
            BlockPos support = pos.relative(facing.getOpposite());
            return level.getBlockState(support).isFaceSturdy(level, support, facing);
        }

        @Override
        protected BlockState updateShape(BlockState state, Direction direction, BlockState neighbor, LevelAccessor level,
                                         BlockPos pos, BlockPos neighborPos) {
            if (direction == state.getValue(FACING).getOpposite() && !state.canSurvive(level, pos)) {
                return Blocks.AIR.defaultBlockState();
            }
            return super.updateShape(state, direction, neighbor, level, pos, neighborPos);
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            int index = switch (state.getValue(FACING)) {
                case NORTH -> 0;
                case EAST -> 1;
                case SOUTH -> 2;
                case WEST -> 3;
                default -> throw new IllegalStateException("Vertical shelf fungus");
            };
            return (state.getValue(LARGE) ? LARGE_SHAPES : SMALL_SHAPES)[index];
        }

        @Override
        protected BlockState rotate(BlockState state, Rotation rotation) {
            return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
        }

        @Override
        protected BlockState mirror(BlockState state, Mirror mirror) {
            return state.rotate(mirror.getRotation(state.getValue(FACING)));
        }

        @Override
        public boolean isValidBonemealTarget(LevelReader level, BlockPos pos, BlockState state) {
            return !state.getValue(LARGE);
        }

        @Override
        public boolean isBonemealSuccess(Level level, RandomSource random, BlockPos pos, BlockState state) {
            return true;
        }

        @Override
        public void performBonemeal(ServerLevel level, RandomSource random, BlockPos pos, BlockState state) {
            level.setBlockAndUpdate(pos, state.setValue(LARGE, true));
        }

        @Override
        public void fallOn(Level level, BlockState state, BlockPos pos, Entity entity, float height) {
            super.fallOn(level, state, pos, entity, entity.isSuppressingBounce() ? height : height * 0.5F);
        }

        @Override
        public void updateEntityAfterFallOn(BlockGetter level, Entity entity) {
            Vec3 velocity = entity.getDeltaMovement();
            if (entity.isSuppressingBounce() || velocity.y >= 0) {
                super.updateEntityAfterFallOn(level, entity);
                return;
            }
            double rebound = -velocity.y * 0.75;
            entity.setDeltaMovement(velocity.x, rebound, velocity.z);
            if (entity instanceof LivingEntity && rebound > 0.05 && !entity.level().isClientSide) {
                entity.playSound(SHELF_BOUNCE.get(), 0.55F, 1.25F);
            }
        }
    }

    private static final class TwoMushroomStew extends SuspiciousStewRecipe {
        private TwoMushroomStew(CraftingBookCategory category) {
            super(category);
        }

        @Override
        public boolean matches(CraftingInput input, Level level) {
            if (input.ingredientCount() != 4 || super.matches(input, level)) {
                return false;
            }
            int fungi = 0;
            int flowers = 0;
            int bowls = 0;
            for (ItemStack stack : input.items()) {
                if (stack.is(SHELF.get().asItem()) || stack.is(Items.BROWN_MUSHROOM) || stack.is(Items.RED_MUSHROOM)) {
                    fungi++;
                } else if (stack.is(ItemTags.SMALL_FLOWERS)) {
                    flowers++;
                } else if (stack.is(Items.BOWL)) {
                    bowls++;
                } else if (!stack.isEmpty()) {
                    return false;
                }
            }
            return fungi == 2 && flowers == 1 && bowls == 1;
        }

        @Override
        public RecipeSerializer<?> getSerializer() {
            return TWO_MUSHROOM_STEW.get();
        }
    }

    private static final class FallenPoplar extends Feature<NoneFeatureConfiguration> {
        private FallenPoplar() {
            super(NoneFeatureConfiguration.CODEC);
        }

        @Override
        public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
            var level = context.level();
            BlockPos start = context.origin();
            RandomSource random = context.random();
            BlockPos stumpGround = start.below();
            if (!level.isEmptyBlock(start) || !level.getBlockState(stumpGround).isFaceSturdy(level, stumpGround, Direction.UP)) {
                return false;
            }

            BlockState upright = BuiltInRegistries.BLOCK.get(POPLAR_LOG).defaultBlockState();
            setBlock(level, start, upright);
            Direction direction = Direction.Plane.HORIZONTAL.getRandomDirection(random);
            int length = 4 + random.nextInt(4);
            int startOffset = 2 + random.nextInt(2);
            for (int offset = 0; offset < length; offset++) {
                BlockPos position = start.relative(direction, startOffset + offset);
                BlockPos ground = position.below();
                if (!level.isEmptyBlock(position) || !level.getBlockState(ground).isFaceSturdy(level, ground, Direction.UP)) {
                    return true;  // The stump still generates when terrain cannot support the fallen trunk.
                }
            }

            BlockState log = upright.setValue(RotatedPillarBlock.AXIS, direction.getAxis());
            for (int offset = 0; offset < length; offset++) {
                BlockPos host = start.relative(direction, startOffset + offset);
                setBlock(level, host, log);
                BlockPos top = host.above();
                BlockState mushroom = Blocks.BROWN_MUSHROOM.defaultBlockState();
                if (random.nextFloat() < 0.1F && level.isEmptyBlock(top) && mushroom.canSurvive(level, top)) {
                    setBlock(level, top, mushroom);
                }
            }
            if (random.nextFloat() < 0.8F) {
                BlockPos host = start.relative(direction, startOffset + random.nextInt(length));
                tryAddShelf(level, random, host);
            }
            return true;
        }
    }

    private static final class ForestFloorDetails extends Feature<NoneFeatureConfiguration> {
        private ForestFloorDetails() {
            super(NoneFeatureConfiguration.CODEC);
        }

        @Override
        public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
            var level = context.level();
            BlockPos start = context.origin();
            Block poplar = BuiltInRegistries.BLOCK.get(POPLAR_LOG);
            if (!level.isEmptyBlock(start) || !BuiltInRegistries.BLOCK.containsKey(LEAF_LITTER)) {
                return false;
            }
            BlockState litter = BuiltInRegistries.BLOCK.get(LEAF_LITTER).defaultBlockState();
            if (litter.canSurvive(level, start)) {
                for (Direction next : Direction.Plane.HORIZONTAL) {
                    if (level.getBlockState(start.relative(next)).is(poplar)) {
                        setBlock(level, start, litter);
                        return true;
                    }
                }
            }
            return false;
        }
    }

    private static boolean tryAddShelf(LevelAccessor level, RandomSource random, BlockPos host) {
        Direction out = Direction.Plane.HORIZONTAL.getRandomDirection(random);
        BlockPos target = host.relative(out);
        BlockState fungus = SHELF.get().at(out, random.nextInt(4) == 0);
        if (level.isEmptyBlock(target) && fungus.canSurvive(level, target)) {
            return level.setBlock(target, fungus, Block.UPDATE_CLIENTS);
        }
        return false;
    }

    private WildernessNature() {}
}

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
