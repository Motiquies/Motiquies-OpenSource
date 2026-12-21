package org.motiquies.fluidmigration;

import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod("moti_fluid_cardboard_compat")
public final class WaterproofCardboardCompat {
    private static final String NAME = "waterproof_cardboard_block";
    private static final ResourceKey<CreativeModeTab> FLUID_LOGISTICS_TAB = ResourceKey.create(
            Registries.CREATIVE_MODE_TAB, ResourceLocation.fromNamespaceAndPath("fluidlogistics", "fluidlogistics_tab"));
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks("fluidlogistics");
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems("fluidlogistics");
    private static final DeferredBlock<WaterproofCardboardBlock> CARDBOARD =
            BLOCKS.registerBlock(NAME, WaterproofCardboardBlock::new,
                    BlockBehaviour.Properties.ofFullCopy(Blocks.MUSHROOM_STEM)
                            .mapColor(MapColor.COLOR_BROWN).sound(SoundType.CHISELED_BOOKSHELF));
    private static final DeferredItem<BlockItem> CARDBOARD_ITEM = ITEMS.registerSimpleBlockItem(NAME, CARDBOARD);

    public WaterproofCardboardCompat(IEventBus bus) {
        BLOCKS.register(bus);
        ITEMS.register(bus);
        bus.addListener(this::addToCreativeTab);
    }

    private void addToCreativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey().equals(FLUID_LOGISTICS_TAB)) {
            event.accept(CARDBOARD_ITEM.get());
        }
    }

    private static final class WaterproofCardboardBlock extends Block {
        WaterproofCardboardBlock(Properties properties) {
            super(properties);
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            super.createBlockStateDefinition(builder);
            builder.add(BlockStateProperties.HORIZONTAL_AXIS);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext context) {
            return defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_AXIS, context.getHorizontalDirection().getAxis());
        }

        @Override
        public BlockState rotate(BlockState state, Rotation rotation) {
            var axis = state.getValue(BlockStateProperties.HORIZONTAL_AXIS);
            var direction = Direction.get(Direction.AxisDirection.POSITIVE, axis);
            return state.setValue(BlockStateProperties.HORIZONTAL_AXIS, rotation.rotate(direction).getAxis());
        }

        @Override
        public BlockState mirror(BlockState state, Mirror mirror) {
            return state;
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/fluid-cardboard
 * Purpose, provenance and license terms: see modules/rc3/fluid-cardboard/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
