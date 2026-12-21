package moe.yuchan.motiquies.wilderness.compat.minor;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.util.random.SimpleWeightedRandomList;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.SpawnData;
import net.minecraft.world.level.Spawner;
import net.minecraft.world.level.block.entity.SpawnerBlockEntity;
import net.minecraft.world.level.block.entity.TrialSpawnerBlockEntity;
import net.minecraft.world.level.block.entity.trialspawner.TrialSpawner;
import net.minecraft.world.level.block.entity.trialspawner.TrialSpawnerConfig;
import net.minecraft.world.level.block.entity.trialspawner.TrialSpawnerState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

import java.util.Optional;

@Mixin(SpawnEggItem.class)
abstract class SpawnEggDataMixin {
    @WrapOperation(method = "useOn", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/Spawner;setEntityId(Lnet/minecraft/world/entity/EntityType;Lnet/minecraft/util/RandomSource;)V"))
    private void motiquies$applyOperatorEntityData(Spawner spawner, EntityType<?> type, RandomSource random,
                                                   Operation<Void> original, UseOnContext context) {
        CustomData custom = context.getItemInHand().get(DataComponents.ENTITY_DATA);
        if (custom == null || !(context.getPlayer() instanceof ServerPlayer player)
                || !player.serverLevel().getServer().getPlayerList().isOp(player.getGameProfile())) {
            original.call(spawner, type, random);
            return;
        }
        CompoundTag entity = custom.copyTag();
        entity.putString("id", BuiltInRegistries.ENTITY_TYPE.getKey(type).toString());
        if (spawner instanceof SpawnerBlockEntity standard) {
            BaseSpawnerDataAccess data = (BaseSpawnerDataAccess) standard.getSpawner();
            data.motiquies$getNextSpawnData(context.getLevel(), random, context.getClickedPos())
                    .getEntityToSpawn().merge(entity);
            standard.setChanged();
        } else if (spawner instanceof TrialSpawnerBlockEntity trial) {
            TrialSpawner controller = trial.getTrialSpawner();
            TrialSpawnerConfigAccess access = (TrialSpawnerConfigAccess) (Object) controller;
            TrialSpawnerConfig normal = motiquies$withSpawnEgg(controller.getNormalConfig(), entity);
            TrialSpawnerConfig ominous = motiquies$withSpawnEgg(controller.getOminousConfig(), entity);
            controller.getData().reset();
            access.motiquies$setNormalConfig(normal);
            access.motiquies$setOminousConfig(ominous);
            trial.setState(context.getLevel(), TrialSpawnerState.INACTIVE);
        } else {
            original.call(spawner, type, random);
        }
    }

    @Unique
    private static TrialSpawnerConfig motiquies$withSpawnEgg(TrialSpawnerConfig old, CompoundTag entity) {
        SpawnData mob = new SpawnData(entity.copy(), Optional.empty(), Optional.empty());
        return new TrialSpawnerConfig(old.spawnRange(), old.totalMobs(), old.simultaneousMobs(),
                old.totalMobsAddedPerPlayer(), old.simultaneousMobsAddedPerPlayer(), old.ticksBetweenSpawn(),
                SimpleWeightedRandomList.single(mob), old.lootTablesToEject(), old.itemsToDropWhenOminous());
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
