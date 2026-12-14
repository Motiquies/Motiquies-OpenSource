package moe.yuchan.motiquies.wilderness.compat.minor;

import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BaseSpawner;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.SpawnData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(BaseSpawner.class)
interface BaseSpawnerDataAccess {
    @Invoker("getOrCreateNextSpawnData")
    SpawnData motiquies$getNextSpawnData(Level level, RandomSource random, BlockPos pos);
}
