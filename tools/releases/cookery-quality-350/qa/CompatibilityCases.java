package org.motiquies.foodqa;

import com.github.ysbbbbbb.kaleidoscopecookery.item.quality.Quality;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.motiquies.foodcompat.LegacyFood;

/** Invoke only from an isolated test mod. Do not bundle this class in the compatibility jar. */
public final class CompatibilityCases {
    private CompatibilityCases() {}

    private static void check(boolean ok, String what) {
        if (!ok) throw new AssertionError(what);
    }

    /** On the client pass a local read-only player. On the server pass a disposable fake player. */
    @SuppressWarnings("unchecked")
    public static void exercise(Player player, boolean tooltip, Consumer<String> output) {
        check(tooltip == player.level().isClientSide, "wrong environment");
        var access = player.registryAccess();
        Item item = BuiltInRegistries.ITEM.get(
                ResourceLocation.fromNamespaceAndPath("kaleidoscope_nether", "everlasting_flame_steak"));
        var key = (DataComponentType<Quality>) BuiltInRegistries.DATA_COMPONENT_TYPE.get(
                ResourceLocation.fromNamespaceAndPath("kaleidoscope_cookery", "quality"));
        check(key != null, "bridge component missing");
        var sample = new ItemStack(item);
        FoodProperties base = sample.get(DataComponents.FOOD);
        check(base != null && !sample.has(key), "base item missing or changed");
        Quality[] cases = {null, Quality.POOR, Quality.STANDARD, Quality.EXCELLENT, Quality.SUPERB};
        int[] percentages = {100,30,60,90,120};

        for (int index = 0; index < cases.length; index++) {
            Quality q = cases[index];
            int pct = percentages[index];
            var before = sample.copy();
            if (q != null) before.set(key,q);
            var saved = before.save(access);
            var stack = ItemStack.parse(access,saved).orElseThrow();
            check(stack.get(key) == q && LegacyFood.read(stack) == q, "round trip");
            FoodProperties actual = stack.getFoodProperties(player);
            int expected = (base.nutrition() * pct + 50) / 100;
            check(actual.nutrition() == expected, "nutrition");
            check(Math.abs(base.saturation() * pct / 100 - actual.saturation()) < .0001f, "saturation");
            check(base.eatSeconds() == actual.eatSeconds()
                    && base.canAlwaysEat() == actual.canAlwaysEat()
                    && base.usingConvertsTo().equals(actual.usingConvertsTo()), "metadata changed");
            if (q == null) check(actual.equals(base), "plain food changed");

            if (tooltip) {
                List<Component> lines = new ArrayList<>();
                var context = Item.TooltipContext.of(player.level());
                item.appendHoverText(stack, context, lines, TooltipFlag.NORMAL);
                var full = stack.getTooltipLines(context, player, TooltipFlag.NORMAL);
                if (q != null) {
                    var label = q.getTooltip().getString();
                    check(lines.stream().anyMatch(c -> c.getString().contains(label)), "quality tooltip");
                }
                check(!full.isEmpty(), "empty tooltip");
                output.accept("hover " + q + " n=" + actual.nutrition()
                        + " effects=" + actual.effects().size() + " lines=" + full.size());
            } else {
                check(player instanceof net.neoforged.neoforge.common.util.FakePlayer, "fake player required");
                player.getCooldowns().removeCooldown(item);
                player.removeAllEffects();
                player.getFoodData().setFoodLevel(0);
                player.getFoodData().setSaturation(0f);
                var returned = stack.finishUsingItem(player.level(),player);
                check(ItemStack.matches(returned, before), "consumed everlasting item");
                int hunger = player.getFoodData().getFoodLevel();
                check(hunger == Math.min(20, expected), "hunger=" + hunger + " expected=" + expected);
                check(player.getCooldowns().isOnCooldown(item), "missing cooldown");
                output.accept("eat " + q + " hunger=" + hunger + " effects="
                        + player.getActiveEffects().size() + " cooldown=ok");
            }
            check(stack.save(access).equals(saved), "stack mutated by test");
            if (q != null) {
                var effect = new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 100, 2);
                var test = new FoodProperties.Builder().nutrition(10).saturationModifier(0.5f)
                        .effect(() -> effect,1f).effect(() -> effect,0.1f).build();
                var scaled = LegacyFood.adjust(test,q);
                check(scaled.effects().size()==1, "probability");
                var e = scaled.effects().getFirst().effect();
                check(e.getDuration()==pct && e.getAmplifier()==2, "effect");
                check(LegacyFood.tooltips(List.of(effect),q).getFirst().getDuration()==pct, "display");
                check(effect.getDuration()==100, "mutated template");
            }
        }
    }
}
