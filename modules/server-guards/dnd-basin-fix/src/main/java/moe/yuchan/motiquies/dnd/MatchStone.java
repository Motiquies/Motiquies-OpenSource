package moe.yuchan.motiquies.dnd;

import java.util.ArrayList;
import java.util.List;
import java.util.Collections;
import dev.lopyluna.dndesires.content.blocks.kinetics.hydraulic_press.HydraulicPressBE;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeHolder;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(value = HydraulicPressBE.class, remap = false)
abstract class MatchStone {
    @Unique private static final ResourceLocation MOTI_STONE =
            ResourceLocation.parse("dndesires:hydraulic_compacting/stone_gen");
    @Unique private static final ResourceLocation MOTI_COBBLE =
            ResourceLocation.parse("dndesires:hydraulic_compacting/cobblestone_gen");

    // Reorder only the two already-matched recipes. Heat and any basin output
    // filter have already been checked by Create. Never mutate a cached list.
    @ModifyExpressionValue(method = "updateBasin()Z", at = @At(value = "INVOKE",
            target = "Ldev/lopyluna/dndesires/content/blocks/kinetics/hydraulic_press/HydraulicPressBE;getMatchingRecipes()Ljava/util/List;"),
            require = 1, allow = 1)
    private List<Recipe<?>> motiquies$preferHeatedStone(List<Recipe<?>> matches) {
        if (matches.size() < 2) return matches;
        var level = ((HydraulicPressBE) (Object) this).getLevel();
        if (level == null || level.isClientSide) return matches;
        var manager = level.getRecipeManager();
        if (manager.byKey(MOTI_COBBLE).map(RecipeHolder::value).orElse(null) != matches.getFirst())
            return matches;
        var stone = manager.byKey(MOTI_STONE).map(RecipeHolder::value).orElse(null);
        if (stone != null) {
            for (int i = 1; i < matches.size(); i++) {
                if (matches.get(i) != stone) continue;
                var ordered = new ArrayList<>(matches);
                Collections.swap(ordered, 0, i);
                return ordered;
            }
        }
        return matches;
    }
}
