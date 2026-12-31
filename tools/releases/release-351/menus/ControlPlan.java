package org.motiquies.menus;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Only plain keys on the official 3.5.0 layout are eligible. Never repurpose a custom chord. */
final class ControlPlan {
    static final String VOICE = "key.voice_chat";
    static final String BACKPACK = "hotKey.fxntstorage.toggle_backpack";
    static final String CRAWL = "key.tacz.crawl.desc";
    static final String ZOOM = "key.modernui.zoom";
    private static final String PREFIX = "key.keyboard.";

    // Unmodified letters are all occupied in the canonical pack. Keep these actions bound.
    private static final List<String> SPARE = List.of("backslash", "insert", "home", "f9",
        "right.control", "comma", "period", "minus", "equal", "semicolon", "apostrophe");
    private record Binding(String id, String former, String preferred) {}
    private static final List<Binding> COLLISIONS = List.of(
        new Binding("key.tacz.melee.desc", "v", "comma"),
        new Binding("key.tacz.zoom.desc", "v", "period"),
        new Binding("key.irons_spellbooks.spellbook_cast", "v", "semicolon"),
        new Binding("key.cataclysm.ability", "v", "minus"),
        new Binding("key.cataclysm.boots_ability", "v", "equal"),
        new Binding("key.synaxis.control_chair.toggle_view_lock", "v", "apostrophe"),
        new Binding("key.l2mods.wheel", "x", "home"),
        new Binding("key.touhou_little_maid.stt_chat.desc", "x", "insert")
    );
    private ControlPlan() {}

    static Map<String,String> changes(Map<String,String> original) {
        var active = new LinkedHashMap<>(original);
        // Creative toolbar loading only acts with a number key. Keep it and Shift+X as-is.
        if (key("v").equals(active.get(BACKPACK))) active.put(BACKPACK, key("x"));
        if (key("f9").equals(active.get(VOICE))) active.put(VOICE, key("v"));
        if (key("c").equals(active.get(ZOOM)) && key("c").equals(active.get(CRAWL))) {
            relocate(active, CRAWL, "right.control");
        }
        for (Binding action : COLLISIONS) {
            String owner = "v".equals(action.former()) ? VOICE : BACKPACK;
            String previous = key(action.former());
            if (previous.equals(active.get(owner)) && previous.equals(active.get(action.id()))) {
                relocate(active, action.id(), action.preferred());
            }
        }
        active.entrySet().removeIf(e -> e.getValue().equals(original.get(e.getKey())));
        return active;
    }

    private static String key(String name) { return PREFIX + name; }
    private static void relocate(Map<String,String> active, String id, String preferred) {
        if (!active.containsValue(key(preferred))) {
            active.put(id, key(preferred));
            return;
        }
        for (String name : SPARE) {
            if (!active.containsValue(key(name))) {
                active.put(id, key(name));
                return;
            }
        }
        // A densely customized layout may have no spare. Keep the user's functioning key.
    }
}
