package moe.motiquies.legacy;

import com.simibubi.create.api.behaviour.movement.MovementBehaviour;
import com.simibubi.create.api.stress.BlockStressValues;
import com.simibubi.create.content.kinetics.drill.*;
import com.simibubi.create.content.kinetics.motor.*;
import com.simibubi.create.content.kinetics.saw.*;
import com.simibubi.create.foundation.blockEntity.behaviour.BlockEntityBehaviour;
import net.minecraft.core.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.*;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.capabilities.*;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import java.util.List;
import java.util.function.Supplier;

@Mod(Legacy.ID)
public final class Legacy {
    public static final String ID = "motiquies_dnd";
    static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(Registries.BLOCK, ID);
    static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, ID);
    static final DeferredRegister<BlockEntityType<?>> TYPES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ID);
    static BlockBehaviour.Properties metal() {
        return BlockBehaviour.Properties.ofFullCopy(Blocks.COPPER_BLOCK).noOcclusion();
    }
    static final Supplier<DrillBlock> DRILL = BLOCKS.register("bronze_drill", () -> new DrillBlock(metal()) {
        @Override public BlockEntityType<? extends DrillBlockEntity> getBlockEntityType() { return DRILLS.get(); }
    });
    static final Supplier<SawBlock> SAW = BLOCKS.register("bronze_saw", () -> new SawBlock(metal()) {
        @Override public BlockEntityType<? extends SawBlockEntity> getBlockEntityType() { return SAWS.get(); }
    });
    static Supplier<CreativeMotorBlock> motor(String name) {
        return BLOCKS.register(name, () -> new CreativeMotorBlock(metal()) {
            @Override public BlockEntityType<? extends CreativeMotorBlockEntity> getBlockEntityType() { return MOTORS.get(); }
        });
    }
    static final Supplier<CreativeMotorBlock> KINETIC = motor("kinetic_motor");
    static final Supplier<CreativeMotorBlock> ACCEL = motor("accelerator_motor");
    static final Supplier<BlockEntityType<DrillBlockEntity>> DRILLS = TYPES.register("bronze_drill",
        () -> BlockEntityType.Builder.<DrillBlockEntity>of(Drill::new, DRILL.get()).build(null));
    static final Supplier<BlockEntityType<SawBlockEntity>> SAWS = TYPES.register("bronze_saw",
        () -> BlockEntityType.Builder.<SawBlockEntity>of(Saw::new, SAW.get()).build(null));
    static final Supplier<BlockEntityType<CreativeMotorBlockEntity>> MOTORS = TYPES.register("motor",
        () -> BlockEntityType.Builder.<CreativeMotorBlockEntity>of(Motor::new, KINETIC.get(), ACCEL.get()).build(null));

    public Legacy(IEventBus bus) {
        for (String name : List.of("bronze_casing","mithril_casing","tin_ore","deepslate_tin_ore"))
            BLOCKS.register(name, () -> new Block(BlockBehaviour.Properties.ofFullCopy(
                name.endsWith("casing") ? Blocks.COPPER_BLOCK :
                name.startsWith("deepslate") ? Blocks.DEEPSLATE_IRON_ORE : Blocks.IRON_ORE)));
        BLOCKS.getEntries().forEach(b -> ITEMS.register(b.getId().getPath(), () -> new BlockItem(b.get(),new Item.Properties())));
        for (String name : List.of("raw_tin","tin_ingot","bronze_ingot","bronze_sheet","mithril_ingot","mithril_sheet","tin_nugget",
                "spectral_ruby","polished_spectral_ruby","chromatic_compound","lapis_alloy","lapis_sheet","incomplete_integrated_circuit",
                "inductive_mechanism","integrated_circuit","integrated_mechanism",
                "incomplete_inductive_mechanism","incomplete_integrated_mechanism"))
            ITEMS.register(name, () -> new Item(new Item.Properties()));
        BLOCKS.register(bus);
        ITEMS.register(bus);
        TYPES.register(bus);
        bus.addListener(this::setup);
        bus.addListener(this::capabilities);
        bus.addListener(this::items);
    }
    void items(BuildCreativeModeTabContentsEvent e) {
        if (e.getTabKey().location().equals(net.minecraft.resources.ResourceLocation.withDefaultNamespace("redstone_blocks")))
            ITEMS.getEntries().forEach(i -> e.accept(i.get()));
    }
    void capabilities(RegisterCapabilitiesEvent e) {
        e.registerBlockEntity(Capabilities.ItemHandler.BLOCK, SAWS.get(),
            (saw, side) -> side == Direction.DOWN ? null : saw.inventory);
    }
    void setup(FMLCommonSetupEvent e) {
        e.enqueueWork(() -> {
            BlockStressValues.IMPACTS.register(DRILL.get(), () -> 12);
            BlockStressValues.IMPACTS.register(SAW.get(), () -> 12);
            BlockStressValues.CAPACITIES.register(KINETIC.get(), () -> 1.5);
            BlockStressValues.CAPACITIES.register(ACCEL.get(), () -> 0);
            BlockStressValues.setGeneratorSpeed(32, true).accept(KINETIC.get());
            BlockStressValues.setGeneratorSpeed(256, true).accept(ACCEL.get());
            MovementBehaviour.REGISTRY.register(DRILL.get(), new DrillMovementBehaviour());
            MovementBehaviour.REGISTRY.register(SAW.get(), new SawMovementBehaviour());
        });
    }
    static final class Drill extends DrillBlockEntity {
        Drill(BlockPos p, BlockState s) { super(DRILLS.get(), p, s); }
        @Override protected float getBreakSpeed() { return Math.abs(getSpeed()) / 40f; }
    }
    static final class Saw extends SawBlockEntity {
        Saw(BlockPos p, BlockState s) {
            super(SAWS.get(), p, s);
            inventory.withSlotLimit(false);
        }
        @Override protected float getBreakSpeed() { return Math.abs(getSpeed()) / 35f; }
    }
    // Do not rely on constructor fields here. Create builds behaviours inside its superclass constructor.
    static final class Motor extends CreativeMotorBlockEntity {
        Motor(BlockPos p, BlockState s) { super(MOTORS.get(), p, s); }
        int limit() { return getBlockState().is(KINETIC.get()) ? 32 : 256; }
        @Override public void addBehaviours(List<BlockEntityBehaviour> list) {
            super.addBehaviours(list);
            if (limit() == 32) {
                list.remove(generatedSpeed);
                generatedSpeed = new KineticScrollValueBehaviour(
                        net.minecraft.network.chat.Component.translatable("create.rotation_speed"),
                        this, generatedSpeed.getSlotPositioning()) {
                    @Override public com.simibubi.create.foundation.blockEntity.behaviour.ValueSettingsBoard createBoard(
                            net.minecraft.world.entity.player.Player player, net.minecraft.world.phys.BlockHitResult hit) {
                        var board = super.createBoard(player, hit);
                        return new com.simibubi.create.foundation.blockEntity.behaviour.ValueSettingsBoard(
                                board.title(), 32, 4, board.rows(), board.formatter());
                    }
                };
                generatedSpeed.withCallback(value -> updateGeneratedRotation());
                list.add(generatedSpeed);
            }
            generatedSpeed.between(-limit(), limit());
            generatedSpeed.value = limit() == 32 ? 8 : 16;
        }
        @Override public float getGeneratedSpeed() {
            BlockState state = getBlockState();
            if (generatedSpeed == null || !(state.is(KINETIC.get()) || state.is(ACCEL.get()))) return 0;
            int rpm = Math.clamp(generatedSpeed.getValue(), -limit(), limit());
            return convertToDirection(rpm, state.getValue(CreativeMotorBlock.FACING));
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc4/dnd-legacy-core
 * Purpose, provenance and license terms: see modules/rc4/dnd-legacy-core/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
