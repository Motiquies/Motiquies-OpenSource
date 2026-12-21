package moe.yuchan.motiquies.wilderness;

import java.util.EnumMap;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

final class WildernessCushions {
    private static final String MOD = MotiquiesWilderness.MOD_ID;
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD);
    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, MOD);
    private static final Map<DyeColor, DeferredItem<CushionItem>> COLORS = new EnumMap<>(DyeColor.class);
    static final DeferredHolder<EntityType<?>, EntityType<Cushion>> CUSHION = ENTITIES.register("cushion", () ->
            EntityType.Builder.<Cushion>of(Cushion::new, MobCategory.MISC).sized(0.875F, 0.125F)
                    .passengerAttachments(0.125F).clientTrackingRange(6).updateInterval(20).build(MOD + ":cushion"));

    static void register(IEventBus modBus) {
        for (DyeColor color : DyeColor.values()) {
            COLORS.put(color, ITEMS.registerItem(color.getName() + "_cushion",
                    properties -> new CushionItem(color, properties), new Item.Properties().stacksTo(16)));
        }
        ENTITIES.register(modBus);
        ITEMS.register(modBus);
        modBus.addListener(WildernessCushions::addCreativeItems);
    }

    private static void addCreativeItems(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey().location().equals(ResourceLocation.withDefaultNamespace("colored_blocks"))) {
            ITEMS.getEntries().forEach(entry -> event.accept(entry.get()));
        }
    }

    static Item item(DyeColor color) {
        return COLORS.get(color).get();
    }

    private static double surface(Level level, BlockPos support) {
        return level.getBlockState(support).getCollisionShape(level, support).max(Direction.Axis.Y, 0.5, 0.5);
    }

    private static final class CushionItem extends Item {
        private final DyeColor color;

        private CushionItem(DyeColor color, Properties properties) {
            super(properties);
            this.color = color;
        }

        @Override
        public InteractionResult useOn(UseOnContext context) {
            if (context.getClickedFace() != Direction.UP) {
                return InteractionResult.PASS;
            }
            Level level = context.getLevel();
            BlockPos support = context.getClickedPos();
            double surface = surface(level, support);
            double y = support.getY() + surface;
            if (!Double.isFinite(surface) || surface <= 0 || y >= level.getMaxBuildHeight()) {
                return InteractionResult.PASS;
            }
            if (context.getPlayer() == null || !level.mayInteract(context.getPlayer(), support)) {
                return InteractionResult.FAIL;
            }
            AABB seat = new AABB(support.getX() + .06, y, support.getZ() + .06,
                    support.getX() + .94, y + .125, support.getZ() + .94);
            if (!level.getEntitiesOfClass(Cushion.class, seat).isEmpty()) {
                return InteractionResult.FAIL;
            }
            if (!level.isClientSide) {
                Cushion cushion = CUSHION.get().create(level);
                if (cushion == null) {
                    return InteractionResult.FAIL;
                }
                cushion.attach(support, y, color);
                if (!level.addFreshEntity(cushion)) {
                    return InteractionResult.FAIL;
                }
                context.getItemInHand().consume(1, context.getPlayer());
                level.playSound(null, support, SoundEvents.WOOL_PLACE, SoundSource.BLOCKS, 0.8F, 1.0F);
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
    }

    static final class Cushion extends Entity {
        private static final EntityDataAccessor<Integer> COLOR =
                SynchedEntityData.defineId(Cushion.class, EntityDataSerializers.INT);
        private BlockPos support;

        private Cushion(EntityType<? extends Cushion> type, Level level) {
            super(type, level);
            setNoGravity(true);
        }

        private void attach(BlockPos support, double height, DyeColor color) {
            this.support = support.immutable();
            setPos(support.getX() + .5, height, support.getZ() + .5);
            entityData.set(COLOR, color.getId());
        }

        DyeColor color() {
            return DyeColor.byId(entityData.get(COLOR));
        }

        @Override
        protected void defineSynchedData(SynchedEntityData.Builder builder) {
            builder.define(COLOR, DyeColor.WHITE.getId());
        }

        @Override
        protected void readAdditionalSaveData(CompoundTag data) {
            support = data.contains("Support") ? BlockPos.of(data.getLong("Support")) : null;
            entityData.set(COLOR, data.getInt("CushionColor"));
        }

        @Override
        protected void addAdditionalSaveData(CompoundTag data) {
            if (support != null) {
                data.putLong("Support", support.asLong());
            }
            data.putInt("CushionColor", color().getId());
        }

        @Override
        public void tick() {
            super.tick();
            if (level().isClientSide || tickCount % 5 != 0) {
                return;
            }
            if (support == null) {
                discard();
            } else if (level().isLoaded(support) && Math.abs(support.getY() + surface(level(), support) - getY()) > 0.001) {
                dropCushion(true);
            }
        }

        @Override
        public boolean isPickable() {
            return isAlive();
        }

        @Override
        public ItemStack getPickResult() {
            return new ItemStack(item(color()));
        }

        @Override
        public InteractionResult interact(Player player, InteractionHand hand) {
            if (!isAlive() || player.isShiftKeyDown() || isVehicle()) {
                return InteractionResult.PASS;
            }
            if (level().isClientSide) {
                return InteractionResult.SUCCESS;
            }
            return player.startRiding(this) ? InteractionResult.CONSUME : InteractionResult.PASS;
        }

        @Override
        public boolean hurt(DamageSource source, float amount) {
            if (level().isClientSide || !isAlive() || isInvulnerableTo(source) || !(source.getEntity() instanceof Player player)
                    || !player.mayInteract(level(), blockPosition())) {
                return false;
            }
            dropCushion(!player.getAbilities().instabuild);
            return true;
        }

        private void dropCushion(boolean drop) {
            ejectPassengers();
            if (drop) {
                spawnAtLocation(item(color()));
            }
            playSound(SoundEvents.WOOL_BREAK, 0.8F, 1.0F);
            discard();
        }
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
