package moe.yuchan.motiquies.wilderness.compat.maps;

import java.util.Optional;
import moe.yuchan.motiquies.wilderness.LegacyExplorerMaps;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.Tag;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ItemStack.class)
abstract class PersistentMapStackMixin {
    @Inject(method = "parse(Lnet/minecraft/core/HolderLookup$Provider;Lnet/minecraft/nbt/Tag;)Ljava/util/Optional;",
            at = @At("RETURN"), cancellable = true)
    private static void motiquies$convertExplorerMap(HolderLookup.Provider registries, Tag tag,
            CallbackInfoReturnable<Optional<ItemStack>> response) {
        ItemStack decoded = response.getReturnValue().orElse(null);
        if (decoded != null) {
            ItemStack converted = LegacyExplorerMaps.afterPersistentRead(decoded);
            if (converted != decoded) {
                response.setReturnValue(Optional.of(converted));
            }
        }
    }
}
