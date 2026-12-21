package org.motiquies.client.tab.mixin;

import org.mods.gd656killicon.client.gui.elements.GDTextRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(value = GDTextRenderer.class, remap = false)
public interface Gd656TextRendererAccessor {
    @Accessor("fontSize")
    void motiquies$setFontSize(float fontSize);
}

/*
 * Motiquies Open Source component source: modules/rc3/gd656-online-roster
 * Purpose, provenance and license terms: see modules/rc3/gd656-online-roster/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
