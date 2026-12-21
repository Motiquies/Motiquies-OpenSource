package org.motiquies.restaurantworkpoint;
import java.util.*;
import org.spongepowered.asm.service.*;

public final class OfflineProperties implements IGlobalPropertyService {
    private record Key(String name) implements IPropertyKey {}
    private final Map<IPropertyKey, Object> values = new HashMap<>();
    public IPropertyKey resolveKey(String name) { return new Key(name); }
    @SuppressWarnings("unchecked") public <T> T getProperty(IPropertyKey key) { return (T)values.get(key); }
    public void setProperty(IPropertyKey key, Object value) { values.put(key, value); }
    @SuppressWarnings("unchecked") public <T> T getProperty(IPropertyKey key, T fallback) { return (T)values.getOrDefault(key, fallback); }
    public String getPropertyString(IPropertyKey key, String fallback) { return String.valueOf(values.getOrDefault(key, fallback)); }
}

/*
 * Motiquies Open Source component source: modules/3.3.0/restaurant-workpoint-e41
 * Purpose, provenance and license terms: see modules/3.3.0/restaurant-workpoint-e41/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
