package pers.solid.mishang.uc.migration.mixin;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.gen.Accessor;

import java.util.Set;

@Mixin(BlockEntityType.class)
public interface BlockEntityTypeAccessor {
    @Accessor("validBlocks")
    Set<Block> mishangEquivalence$getValidBlocks();

    @Mutable
    @Accessor("validBlocks")
    void mishangEquivalence$setValidBlocks(Set<Block> validBlocks);
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/mishanguc-pale-oak-equivalence--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/mishanguc-pale-oak-equivalence--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
