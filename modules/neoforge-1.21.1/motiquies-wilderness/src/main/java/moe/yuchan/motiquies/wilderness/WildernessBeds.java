package moe.yuchan.motiquies.wilderness;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.stats.StatFormatter;
import net.minecraft.stats.Stats;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BedBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BedPart;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerSetSpawnEvent;
import net.neoforged.neoforge.event.entity.player.PlayerWakeUpEvent;
import net.neoforged.neoforge.registries.DeferredRegister;

import static moe.yuchan.motiquies.wilderness.MotiquiesWilderness.MOD_ID;

final class WildernessBeds {
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD_ID);
    private static final DeferredRegister<ResourceLocation> CUSTOM_STATS =
            DeferredRegister.create(Registries.CUSTOM_STAT, MOD_ID);
    private static final ResourceLocation STRAW_SLEEP = ResourceLocation.fromNamespaceAndPath(MOD_ID, "sleep_in_straw_bed");
    private static final ThreadLocal<SleepAttempt> SLEEP_ATTEMPT = new ThreadLocal<>();

    static void register(IEventBus bus) {
        var bed = BLOCKS.register("straw_bed", () -> new StrawBed(BlockBehaviour.Properties.ofFullCopy(Blocks.YELLOW_BED)));
        ITEMS.registerSimpleBlockItem(bed);
        CUSTOM_STATS.register("sleep_in_straw_bed", () -> STRAW_SLEEP);
        BLOCKS.register(bus);
        ITEMS.register(bus);
        CUSTOM_STATS.register(bus);
        NeoForge.EVENT_BUS.addListener(WildernessBeds::keepExistingSpawn);
        NeoForge.EVENT_BUS.addListener(WildernessBeds::onWake);
    }

    private static void keepExistingSpawn(PlayerSetSpawnEvent event) {
        SleepAttempt attempt = SLEEP_ATTEMPT.get();
        if (attempt != null && attempt.player == event.getEntity() && attempt.pos.equals(event.getNewSpawn())
                && attempt.player.level().dimension().equals(event.getSpawnLevel()) && !event.isForced()) {
            event.setCanceled(true);
        }
    }

    private static void onWake(PlayerWakeUpEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        ServerLevel level = player.serverLevel();
        player.getSleepingPos().ifPresent(pos -> {
            BlockState state = level.getBlockState(pos);
            if (state.getBlock() instanceof StrawBed bed && state.getValue(StrawBed.USED)) {
                // Let vanilla clear occupancy and move the player before removing the bed.
                level.scheduleTick(pos, bed, 1);
            }
        });
    }

    private record SleepAttempt(ServerPlayer player, BlockPos pos) {}

    private static final class StrawBed extends BedBlock {
        private static final BooleanProperty USED = BooleanProperty.create("used");
        private static final VoxelShape MAT = Block.box(0, 0, 0, 16, 5, 16);

        StrawBed(BlockBehaviour.Properties properties) {
            super(DyeColor.YELLOW, properties);
            registerDefaultState(defaultBlockState().setValue(USED, false));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            super.createBlockStateDefinition(builder);
            builder.add(USED);
        }

        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return null;
        }

        @Override
        protected RenderShape getRenderShape(BlockState state) {
            return RenderShape.MODEL;
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
            return MAT;
        }

        @Override
        protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player,
                                                   BlockHitResult hit) {
            if (!(player instanceof ServerPlayer sleeper)) {
                return InteractionResult.SUCCESS;
            }
            BlockPos head = state.getValue(PART) == BedPart.HEAD ? pos : pos.relative(state.getValue(FACING));
            BlockState headState = level.getBlockState(head);
            if (!headState.is(this) || headState.getValue(PART) != BedPart.HEAD) {
                return InteractionResult.CONSUME;
            }
            if (!BedBlock.canSetSpawn(level)) {
                level.removeBlock(head, false);
                player.displayClientMessage(Component.translatable("block.motiquies_wilderness.straw_bed.invalid_dimension"), true);
                return InteractionResult.CONSUME;
            }
            if (headState.getValue(USED)) {
                player.displayClientMessage(Component.translatable("block.minecraft.bed.occupied"), true);
                return InteractionResult.CONSUME;
            }

            SleepAttempt previous = SLEEP_ATTEMPT.get();
            SLEEP_ATTEMPT.set(new SleepAttempt(sleeper, head));
            try {
                sleeper.startSleepInBed(head).ifLeft(problem -> {
                    if (problem.getMessage() != null) {
                        sleeper.displayClientMessage(problem.getMessage(), true);
                    }
                }).ifRight(ignored -> {
                    BlockState current = level.getBlockState(head);
                    if (current.is(this)) {
                        level.setBlock(head, current.setValue(USED, true), Block.UPDATE_ALL);
                        sleeper.awardStat(Stats.CUSTOM.get(STRAW_SLEEP, StatFormatter.DEFAULT));
                    }
                });
            } finally {
                if (previous == null) {
                    SLEEP_ATTEMPT.remove();
                } else {
                    SLEEP_ATTEMPT.set(previous);
                }
            }
            return InteractionResult.CONSUME;
        }

        @Override
        protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
            if (state.getValue(USED) && !state.getValue(OCCUPIED)) {
                level.removeBlock(pos, false);
            }
        }
    }

    private WildernessBeds() {}
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
