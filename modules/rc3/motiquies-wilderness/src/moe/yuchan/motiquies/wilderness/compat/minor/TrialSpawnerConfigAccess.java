package moe.yuchan.motiquies.wilderness.compat.minor;

import net.minecraft.world.level.block.entity.trialspawner.TrialSpawner;
import net.minecraft.world.level.block.entity.trialspawner.TrialSpawnerConfig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(TrialSpawner.class)
interface TrialSpawnerConfigAccess {
    @Mutable
    @Accessor("normalConfig")
    void motiquies$setNormalConfig(TrialSpawnerConfig config);

    @Mutable
    @Accessor("ominousConfig")
    void motiquies$setOminousConfig(TrialSpawnerConfig config);
}
