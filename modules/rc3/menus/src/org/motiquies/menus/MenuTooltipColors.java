package org.motiquies.menus;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderTooltipEvent;

@EventBusSubscriber(modid = "motiquies_menus", value = Dist.CLIENT)
public final class MenuTooltipColors {
    private MenuTooltipColors() {
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void apply(RenderTooltipEvent.Color event) {
        if (!MenuTheme.usesWebsiteControls()) return;
        event.setBackground(MenuTheme.selectionColor());
        event.setBorderStart(MenuTheme.lineColor());
        event.setBorderEnd(MenuTheme.lineColor());
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
