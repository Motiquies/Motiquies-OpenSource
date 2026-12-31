package org.motiquies.menus;
import java.util.*;
import static org.motiquies.menus.ControlPlan.*;

public class ControlCases {
    private static final String K="key.keyboard.";
    private static final String PTT="key.push_to_talk";
    private static final String CHORD="key.showcaseitem.showcaseitem";

    static void assertOnce(Map<String,String> before) {
        var patch=changes(before);
        var after=new LinkedHashMap<>(before);
        after.putAll(patch);
        if(!changes(after).isEmpty()) throw new AssertionError("not idempotent");
        if(!after.get(PTT).equals(before.get(PTT))) throw new AssertionError("changed push-to-talk");
        if(!after.get(CHORD).equals(before.get(CHORD))) throw new AssertionError("changed user chord");
        for (var e:patch.entrySet()) if(Collections.frequency(after.values(),e.getValue())!=1)
            throw new AssertionError("collision on "+e);
    }
    public static void main(String[] args) {
        var before=new LinkedHashMap<String,String>();
        before.put(PTT,K+"f1");before.put(VOICE,K+"f9");before.put(BACKPACK,K+"v");
        before.put(CRAWL,K+"c");before.put(ZOOM,K+"c");before.put(CHORD,K+"x:SHIFT");
        for (var id:List.of("key.tacz.melee.desc","key.tacz.zoom.desc","key.irons_spellbooks.spellbook_cast",
            "key.cataclysm.ability","key.cataclysm.boots_ability","key.synaxis.control_chair.toggle_view_lock"))
            before.put(id,K+"v");
        before.put("key.l2mods.wheel",K+"x");before.put("key.touhou_little_maid.stt_chat.desc",K+"x");
        var patch=changes(before);
        assert patch.size()==11;
        assert (K+"v").equals(patch.get(VOICE));
        assert (K+"x").equals(patch.get(BACKPACK));
        assert (K+"right.control").equals(patch.get(CRAWL));
        assertOnce(before);
        before.put("other",K+"right.control");
        assertOnce(before);
        assert !changes(before).get(CRAWL).equals(K+"right.control");
        before.put(VOICE,K+"v");
        before.put(BACKPACK,K+"x");
        before.put(CRAWL,K+"right.alt");
        assertOnce(before);
        for(String s:List.of("unknown","v:SHIFT","c:ALT","f9:CONTROL","y")) {
            var custom=new LinkedHashMap<>(before);
            for(String id:List.of(VOICE,BACKPACK,CRAWL,ZOOM,PTT)) custom.put(id,K+s);
            if(!changes(custom).isEmpty())throw new AssertionError(s);
        }
        System.out.println("Default bindings, held keys, chords, collision fallback and repeat tests passed");
    }
}
