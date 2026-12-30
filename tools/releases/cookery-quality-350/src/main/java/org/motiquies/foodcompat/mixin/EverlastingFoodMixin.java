package org.motiquies.foodcompat.mixin;

import com.bmt.kaleidoscope_nether.item.EverlastingFoodItem;
import com.github.ysbbbbbb.kaleidoscopecookery.item.quality.Quality;
import java.util.List;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.ItemStack;
import org.motiquies.foodcompat.LegacyFood;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Only these call sites still link to APIs removed in Cookery 1.8.
 * Keep both upstream cache functions and the original consumption / cooldown path.
 */
@Mixin(value = EverlastingFoodItem.class, remap = false)
abstract class EverlastingFoodMixin {
    private static final String API =
            "Lcom/github/ysbbbbbb/kaleidoscopecookery/item/quality/QualityUtils;";
    private static final String QUALITY =
            "Lcom/github/ysbbbbbb/kaleidoscopecookery/item/quality/Quality;";
    private static final String STACK = "Lnet/minecraft/world/item/ItemStack;";
    private static final String FOOD = "Lnet/minecraft/world/food/FoodProperties;";

    @Redirect(method = {"appendHoverText", "getFoodProperties"}, require = 2, allow = 2,
            at = @At(value = "INVOKE", target = API + "hasQuality(" + STACK + ")Z"))
    private boolean motiquies$hasQuality(ItemStack item) {
        return LegacyFood.read(item) != null;
    }

    @Redirect(method = {"appendHoverText", "getFoodProperties"}, require = 2, allow = 2,
            at = @At(value = "INVOKE", target = API + "getQuality(" + STACK + ")" + QUALITY))
    private Quality motiquies$readQuality(ItemStack item) {
        Quality value = LegacyFood.read(item);
        return value == null ? Quality.STANDARD : value;
    }

    @Redirect(method = "lambda$new$0", require = 1, allow = 1,
            at = @At(value = "INVOKE", target = API + "modifyEffects(Ljava/util/List;"
                    + QUALITY + ")Ljava/util/List;"))
    private List<MobEffectInstance> motiquies$effects(List<MobEffectInstance> base, Quality quality) {
        return LegacyFood.tooltips(base, quality);
    }

    @Redirect(method = "lambda$new$1", require = 1, allow = 1,
            at = @At(value = "INVOKE", target = API + "modifyFoodProperties(" + FOOD + QUALITY + ")" + FOOD))
    private static FoodProperties motiquies$food(FoodProperties base, Quality quality) {
        return LegacyFood.adjust(base, quality);
    }
}
