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

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
