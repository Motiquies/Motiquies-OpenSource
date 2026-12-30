package org.motiquies.foodcompat;

import com.github.ysbbbbbb.kaleidoscopecookery.item.quality.Quality;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.food.FoodProperties.PossibleEffect;
import net.minecraft.world.item.ItemStack;

/** Read legacy quality only. An ordinary 1.8 stack never enters the scaling path. */
public final class LegacyFood {
    private static final ResourceLocation ID =
            ResourceLocation.fromNamespaceAndPath("kaleidoscope_cookery", "quality");

    private LegacyFood() {}

    public static Quality read(ItemStack stack) {
        DataComponentType<?> key = BuiltInRegistries.DATA_COMPONENT_TYPE.get(ID);
        if (key == null || stack.isEmpty()) return null;
        Object raw = stack.get(key);
        return raw instanceof Quality quality ? quality : null;
    }

    // Historical food scaling is unrelated to 1.8's crafting output multiplier.
    static double factor(Quality quality) {
        return switch (quality) {
            case POOR -> 0.3;
            case STANDARD -> 0.6;
            case EXCELLENT -> 0.9;
            case SUPERB -> 1.2;
        };
    }

    private static MobEffectInstance scaled(MobEffectInstance base, double scale) {
        int ticks = (int) Math.round(base.getDuration() * scale);
        if (ticks < 1) return null;
        return new MobEffectInstance(base.getEffect(), ticks, base.getAmplifier());
    }

    public static List<MobEffectInstance> tooltips(List<MobEffectInstance> src, Quality quality) {
        double scale = factor(quality);
        List<MobEffectInstance> display = new ArrayList<>(src.size());
        for (MobEffectInstance base : src) {
            MobEffectInstance line = scaled(base, scale);
            if (line != null) display.add(line);
        }
        return display;
    }

    public static FoodProperties adjust(FoodProperties src, Quality quality) {
        double scale = factor(quality);
        List<PossibleEffect> effects = new ArrayList<>();
        for (PossibleEffect entry : src.effects()) {
            // The legacy recipe included guaranteed effects only.
            if (entry.probability() < 1.0f) continue;
            MobEffectInstance effect = scaled(entry.effect(), scale);
            if (effect != null) {
                effects.add(new PossibleEffect(() -> new MobEffectInstance(effect), entry.probability()));
            }
        }
        int nutrition = (int) Math.round(src.nutrition() * scale);
        float saturation = src.saturation() * (float) scale;
        return new FoodProperties(nutrition, saturation, src.canAlwaysEat(), src.eatSeconds(),
                src.usingConvertsTo(), effects);
    }
}
