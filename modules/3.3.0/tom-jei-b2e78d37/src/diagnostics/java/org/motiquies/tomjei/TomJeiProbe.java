package org.motiquies.tomjei;

import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import org.motiquies.tomjei.mixin.TomJeiRuntimeAccess;

public final class TomJeiProbe {
    private TomJeiProbe() {}

    /** Call through Minecraft.execute on the render thread, without synthesizing input. */
    public static Map<String, Object> snapshot() {
        var minecraft = Minecraft.getInstance();
        if (!minecraft.isSameThread()) throw new IllegalStateException("Run snapshot on the Minecraft client thread");
        var screen = minecraft.screen;
        var result = new LinkedHashMap<String, Object>();
        result.put("screenClass", screen == null ? null : screen.getClass().getName());
        result.put("tomScreen", screen instanceof TomSearchProbeView);
        if (screen instanceof TomSearchProbeView tom) {
            result.put("tomText", tom.motiquies$searchText());
            result.put("tomFocused", tom.motiquies$searchFocused());
            result.put("tomSearchType", tom.motiquies$searchMode());
        }
        var runtime = TomJeiRuntimeAccess.motiquies$getRuntime();
        result.put("jeiRuntimeAvailable", runtime != null);
        if (runtime != null) {
            result.put("jeiText", runtime.getIngredientFilter().getFilterText());
            result.put("jeiFocused", runtime.getIngredientListOverlay().hasKeyboardFocus());
        }
        return result;
    }
}
