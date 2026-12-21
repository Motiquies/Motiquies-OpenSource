package moe.yuchan.motiquies.wilderness;

import java.util.Map;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.item.component.MapDecorations;
import net.minecraft.world.level.saveddata.maps.MapDecorationType;
import net.minecraft.world.level.saveddata.maps.MapDecorationTypes;

public final class LegacyExplorerMaps {
    private static final String TARGET_MARKER = "+";
    private static final ResourceKey<MapDecorationType> RED_CROSS = MapDecorationTypes.RED_X.unwrapKey().orElseThrow();
    private static final Map<ResourceKey<MapDecorationType>, Upgrade> UPGRADES = Map.ofEntries(
            upgrade(MapDecorationTypes.WOODLAND_MANSION, "mansion", "mansion"),
            upgrade(MapDecorationTypes.OCEAN_MONUMENT, "monument", "monument"),
            upgrade(MapDecorationTypes.RED_X, "buried_treasure", "buried_treasure"),
            upgrade(MapDecorationTypes.DESERT_VILLAGE, "village_desert", "village_desert"),
            upgrade(MapDecorationTypes.PLAINS_VILLAGE, "village_plains", "village_plains"),
            upgrade(MapDecorationTypes.SAVANNA_VILLAGE, "village_savanna", "village_savanna"),
            upgrade(MapDecorationTypes.SNOWY_VILLAGE, "village_snowy", "village_snowy"),
            upgrade(MapDecorationTypes.TAIGA_VILLAGE, "village_taiga", "village_taiga"),
            upgrade(MapDecorationTypes.JUNGLE_TEMPLE, "explorer_jungle", "jungle_pyramid"),
            upgrade(MapDecorationTypes.SWAMP_HUT, "explorer_swamp", "swamp_hut"),
            upgrade(MapDecorationTypes.TRIAL_CHAMBERS, "trial_chambers", "trial_chambers"));

    private record Upgrade(String vanillaName, ResourceLocation item) {}

    private LegacyExplorerMaps() {}

    public static ItemStack afterPersistentRead(ItemStack stack) {
        if (!stack.is(Items.FILLED_MAP) || !stack.has(DataComponents.MAP_ID)) {
            return stack;
        }
        MapDecorations decorations = stack.get(DataComponents.MAP_DECORATIONS);
        if (decorations == null) {
            return stack;
        }
        // Both vanilla loot and villager trades use the exact '+' entry for their target.
        MapDecorations.Entry target = decorations.decorations().get(TARGET_MARKER);
        if (target == null) {
            return stack;
        }
        var marker = target.type().unwrapKey().orElse(null);
        if (marker == null) {
            return stack;
        }
        Upgrade upgrade = UPGRADES.get(marker);
        if (upgrade == null || hasOtherExplorerTarget(decorations)) {
            return stack;
        }

        Component itemName = stack.get(DataComponents.ITEM_NAME);
        if (itemName != null && !hasTranslation(itemName, upgrade.vanillaName())) {
            return stack;
        }
        // A red cross can also be used by other datapacks. Require the vanilla treasure name.
        if (RED_CROSS.equals(marker) && itemName == null
                && !hasTranslation(stack.get(DataComponents.CUSTOM_NAME), upgrade.vanillaName())) {
            return stack;
        }

        var replacement = BuiltInRegistries.ITEM.getOptional(upgrade.item()).orElse(null);
        return replacement instanceof MapItem ? stack.transmuteCopy(replacement) : stack;
    }

    private static boolean hasOtherExplorerTarget(MapDecorations decorations) {
        for (var entry : decorations.decorations().entrySet()) {
            if (!TARGET_MARKER.equals(entry.getKey()) && (entry.getValue().type().value().explorationMapElement()
                    || entry.getValue().type().is(RED_CROSS))) {
                return true;
            }
        }
        return false;
    }

    private static boolean hasTranslation(Component text, String key) {
        return text != null && text.getContents() instanceof TranslatableContents translation && translation.getKey().equals(key);
    }

    private static Map.Entry<ResourceKey<MapDecorationType>, Upgrade> upgrade(Holder<MapDecorationType> marker,
            String vanillaName, String item) {
        return Map.entry(marker.unwrapKey().orElseThrow(), new Upgrade("filled_map." + vanillaName,
                ResourceLocation.fromNamespaceAndPath(MotiquiesWilderness.MOD_ID, item + "_map")));
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
