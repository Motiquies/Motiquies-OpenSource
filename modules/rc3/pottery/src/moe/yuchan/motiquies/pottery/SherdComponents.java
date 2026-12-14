package moe.yuchan.motiquies.pottery;

import net.minecraft.core.HolderLookup;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.level.block.entity.DecoratedPotBlockEntity;

import java.util.List;

public final class SherdComponents {
    private static final String KEY = "motiquies_pottery:sherd_components_v1";
    private static final List<String> SIDES = List.of("back", "left", "right", "front");

    private SherdComponents() {
    }

    public static void preserve(CraftingInput input, HolderLookup.Provider registries, ItemStack pot) {
        var payload = new CompoundTag();
        for (int side = 0; side < SIDES.size(); side++) {
            var ingredient = input.getItem(1 + side * 2);
            if (!ingredient.isEmpty()
                    && !ItemStack.isSameItemSameComponents(ingredient, ingredient.getItem().getDefaultInstance())) {
                payload.put(SIDES.get(side), ingredient.copyWithCount(1).save(registries));
            }
        }
        copyToPot(pot, payload);
    }

    public static CompoundTag read(DecoratedPotBlockEntity pot) {
        // The vanilla block entity already persists item components it does not consume.
        return read(pot.components().get(DataComponents.CUSTOM_DATA));
    }

    private static CompoundTag read(CustomData data) {
        if (data == null || !data.contains(KEY)) return new CompoundTag();
        return data.copyTag().getCompound(KEY);
    }

    public static CompoundTag renderPatterns(CustomData data) {
        var payload = read(data);
        if (payload.isEmpty()) return payload;
        var patterns = new CompoundTag();
        for (String side : SIDES) {
            var components = payload.getCompound(side).getCompound("components");
            if (components.contains(PotteryPattern.COMPONENT, Tag.TAG_STRING)) {
                var id = ResourceLocation.tryParse(components.getString(PotteryPattern.COMPONENT));
                if (id != null) patterns.putString(side, id.toString());
            }
        }
        return patterns;
    }

    public static ItemStack restore(CompoundTag payload, int side, HolderLookup.Provider registries, ItemStack fallback) {
        if (side >= SIDES.size() || !payload.contains(SIDES.get(side), Tag.TAG_COMPOUND)) return fallback;
        return ItemStack.parse(registries, payload.getCompound(SIDES.get(side)))
                .filter(stack -> !stack.isEmpty() && stack.is(fallback.getItem()))
                .map(stack -> stack.copyWithCount(fallback.getCount()))
                .orElse(fallback);
    }

    public static void copyToPot(ItemStack pot, CompoundTag payload) {
        if (!payload.isEmpty()) CustomData.update(DataComponents.CUSTOM_DATA, pot, tag -> tag.put(KEY, payload.copy()));
    }
}
