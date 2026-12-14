package net.conczin.immersive_paintings.neoforge.compat;

import java.util.UUID;

/** A press follows exactly one entity, image revision and viewing language. */
final class PaintingRequest {
    private UUID entity;
    private Object key;
    private long until;
    private boolean waiting;
    void clear() { entity = null; key = null; waiting = false; }
    boolean active() { return key != null; }
    boolean waiting() { return waiting; }
    boolean matches(Object k) { return k.equals(key); }
    boolean accept(UUID target, Object image, boolean press, long now) {
        if (now >= until || !target.equals(entity) || !matches(image)) clear();
        if (press) {
            if (active()) { clear(); return false; }
            entity = target;
            key = image;
            until = now + 60000;
            waiting = true;
        }
        return active();
    }
    boolean take() { boolean ready = waiting; waiting = false; return ready; }
}
