package moe.yuchan.motiquies.wilderness;

import java.util.function.Supplier;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.item.BoatItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.asm.enumextension.EnumProxy;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class WildernessBoats {
    private static final String MOD = MotiquiesWilderness.MOD_ID;
    private static final ResourceLocation TOOLS_TAB = ResourceLocation.withDefaultNamespace("tools_and_utilities");
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD);
    private static final DeferredItem<BoatItem> BOAT = ITEMS.registerItem("poplar_boat",
            settings -> new BoatItem(false, poplarType(), settings), new Item.Properties().stacksTo(1));
    private static final DeferredItem<BoatItem> CHEST_BOAT = ITEMS.registerItem("poplar_chest_boat",
            settings -> new BoatItem(true, poplarType(), settings), new Item.Properties().stacksTo(1));

    public static final EnumProxy<Boat.Type> POPLAR = new EnumProxy<>(Boat.Type.class,
            (Supplier<Block>) WildernessBuilding::poplarPlanks, MOD + ":poplar",
            (Supplier<Item>) BOAT::get, (Supplier<Item>) CHEST_BOAT::get, (Supplier<Item>) () -> Items.STICK, false);

    private static Boat.Type poplarType() {
        return POPLAR.getValue();
    }

    static void register(IEventBus modBus) {
        ITEMS.register(modBus);
        modBus.addListener(WildernessBoats::addCreativeItems);
    }

    private static void addCreativeItems(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey().location().equals(TOOLS_TAB)) {
            event.accept(BOAT.get());
            event.accept(CHEST_BOAT.get());
        }
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
