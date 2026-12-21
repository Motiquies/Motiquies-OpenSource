package moe.yuchan.motiquies.pottery.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import moe.yuchan.motiquies.pottery.SherdComponents;
import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.DecoratedPotBlock;
import net.minecraft.world.level.block.entity.DecoratedPotBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.List;
import java.util.function.Consumer;

@Mixin(DecoratedPotBlock.class)
abstract class DecoratedPotBlockMixin {
    @WrapOperation(method = "getDrops",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/storage/loot/LootParams$Builder;withDynamicDrop(Lnet/minecraft/resources/ResourceLocation;Lnet/minecraft/world/level/storage/loot/LootParams$DynamicDrop;)Lnet/minecraft/world/level/storage/loot/LootParams$Builder;"))
    private LootParams.Builder motiquies$restoreShatteredSherds(LootParams.Builder builder, ResourceLocation id,
                                                               LootParams.DynamicDrop vanillaDrop,
                                                               Operation<LootParams.Builder> original) {
        var entity = builder.getOptionalParameter(LootContextParams.BLOCK_ENTITY);
        if (!(entity instanceof DecoratedPotBlockEntity pot)) return original.call(builder, id, vanillaDrop);
        var payload = SherdComponents.read(pot);
        if (payload.isEmpty()) return original.call(builder, id, vanillaDrop);

        var registries = builder.getLevel().registryAccess();
        return original.call(builder, id, (LootParams.DynamicDrop) consumer -> vanillaDrop.add(new Consumer<>() {
            private int side;

            @Override
            public void accept(ItemStack stack) {
                consumer.accept(SherdComponents.restore(payload, side++, registries, stack));
            }
        }));
    }

    @Inject(method = "getDrops", at = @At("RETURN"))
    private void motiquies$preserveIntactPot(BlockState state, LootParams.Builder builder,
                                            CallbackInfoReturnable<List<ItemStack>> callback) {
        var entity = builder.getOptionalParameter(LootContextParams.BLOCK_ENTITY);
        if (!(entity instanceof DecoratedPotBlockEntity pot)) return;
        var payload = SherdComponents.read(pot);
        if (payload.isEmpty()) return;

        for (ItemStack drop : callback.getReturnValue()) {
            if (drop.is(Items.DECORATED_POT) && pot.getDecorations().equals(drop.get(DataComponents.POT_DECORATIONS))) {
                SherdComponents.copyToPot(drop, payload);
            }
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/pottery
 * Purpose, provenance and license terms: see modules/rc3/pottery/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
