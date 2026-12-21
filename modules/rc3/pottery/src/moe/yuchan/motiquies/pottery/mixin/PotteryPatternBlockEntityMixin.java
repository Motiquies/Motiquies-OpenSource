package moe.yuchan.motiquies.pottery.mixin;

import moe.yuchan.motiquies.pottery.PotteryPattern;
import moe.yuchan.motiquies.pottery.SherdComponents;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.DecoratedPotBlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(DecoratedPotBlockEntity.class)
abstract class PotteryPatternBlockEntityMixin implements PotteryPattern.Display {
    @Unique private CompoundTag motiquies$patterns;

    @Override
    public CompoundTag motiquies$renderPatterns() {
        return motiquies$patterns;
    }

    @Inject(method = "getUpdateTag", at = @At("RETURN"))
    private void motiquies$sendPatternIds(HolderLookup.Provider registries, CallbackInfoReturnable<CompoundTag> callback) {
        var pot = (DecoratedPotBlockEntity) (Object) this;
        var ids = SherdComponents.renderPatterns(pot.components().get(DataComponents.CUSTOM_DATA));
        if (!ids.isEmpty()) callback.getReturnValue().put(PotteryPattern.UPDATE_TAG, ids);
    }

    @Inject(method = "loadAdditional", at = @At("RETURN"))
    private void motiquies$readPatternIds(CompoundTag tag, HolderLookup.Provider registries, CallbackInfo callback) {
        motiquies$patterns = tag.contains(PotteryPattern.UPDATE_TAG) ? tag.getCompound(PotteryPattern.UPDATE_TAG) : null;
    }

    @Inject(method = "setFromItem", at = @At("RETURN"))
    private void motiquies$readItemPatterns(ItemStack item, CallbackInfo callback) {
        var ids = SherdComponents.renderPatterns(item.get(DataComponents.CUSTOM_DATA));
        motiquies$patterns = ids.isEmpty() ? null : ids;
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/pottery
 * Purpose, provenance and license terms: see modules/rc3/pottery/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
