package org.motiquies.motion;

/**
 * A cache scoped to one synchronous scan. Only the player's worn ring is
 * shared; entity visibility, distance and all other conditions run as usual.
 */
public final class RadarPass {
    private static final ThreadLocal<RadarPass> SCAN = new ThreadLocal<>();

    private final RadarPass parent;
    private final Object viewer;
    private Object item;
    private boolean equipped;

    private RadarPass(Object viewer) {
        this.parent = SCAN.get();
        this.viewer = viewer;
        SCAN.set(this);
    }

    public static RadarPass enter(Object viewer) { return new RadarPass(viewer); }

    public void exit() {
        if (parent == null) SCAN.remove();
        else SCAN.set(parent);
    }

    public static RadarPass forPlayer(Object viewer) {
        RadarPass pass = SCAN.get();
        return viewer != null && pass != null && pass.viewer == viewer ? pass : null;
    }

    public boolean has(Object item) { return this.item == item && item != null; }
    public boolean value() { return equipped; }

    public boolean remember(Object item, boolean equipped) {
        this.item = item;
        this.equipped = equipped;
        return equipped;
    }
}
