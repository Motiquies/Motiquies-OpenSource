package org.motiquies.menus;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.client.gui.components.AbstractWidget;

final class MenuMotion {
    record Ripple(int x, int y, long began) {
    }

    record BrandTurn(boolean chinese, boolean leaving, long elapsed) {
        double progress(int glyph) {
            int delay = glyph * (leaving ? 28 : 46);
            int duration = leaving ? 320 : 480;
            return ease(fraction(elapsed, delay, duration), .2, .78, .18, 1);
        }
    }

    final long began;
    final Deque<Ripple> ripples = new ArrayDeque<>(4);
    final Map<AbstractWidget, ButtonMotion> buttons = new WeakHashMap<>();
    double x;
    double y;
    double opacity;
    double lift;
    boolean pointerInside;
    private long lastFrame;
    private long clickBegan = -1;
    private int previousX;
    private int previousY;
    private int previousWidth;
    private int previousHeight;

    MenuMotion(long now) {
        began = now;
        lastFrame = now;
    }

    void update(long now, int mouseX, int mouseY, int width, int height, boolean acceptsPointer) {
        boolean inside = acceptsPointer && mouseX >= 0 && mouseX < width && mouseY >= 0 && mouseY < height;
        boolean resized = previousWidth != width || previousHeight != height;
        if (resized) {
            x = 0;
            y = 0;
            opacity = 0;
            pointerInside = false;
            ripples.clear();
            clickBegan = -1;
        } else if (inside && (mouseX != previousX || mouseY != previousY)) {
            pointerInside = true;
        }
        pointerInside &= inside;
        previousX = mouseX;
        previousY = mouseY;
        previousWidth = width;
        previousHeight = height;
        double frames = Math.clamp((now - lastFrame) / (1000.0 / 60), 0, 6);
        lastFrame = now;
        double weight = 1 - Math.pow(pointerInside ? .88 : .925, frames);
        x += ((pointerInside ? mouseX * 2.0 / width - 1 : 0) - x) * weight;
        y += ((pointerInside ? mouseY * 2.0 / height - 1 : 0) - y) * weight;
        opacity += ((pointerInside ? 1 : 0) - opacity) * (1 - Math.pow(.80, frames));
        if (!ripples.isEmpty() && fraction(now, ripples.getFirst().began(), 650) == 1) {
            ripples.removeIf(ripple -> fraction(now, ripple.began(), 650) == 1);
        }
        lift = clickBegan < 0 ? 0 : Math.sin(Math.PI * fraction(now, clickBegan, 520));
    }

    void click(int x, int y, long now) {
        if (ripples.size() == 4) {
            ripples.removeFirst();
        }
        ripples.addLast(new Ripple(x, y, now));
        clickBegan = now;
    }

    static BrandTurn navigationBrand(boolean chinese, long elapsed, boolean reduced) {
        if (reduced) return new BrandTurn(chinese, false, 1000);
        elapsed = Math.max(0, elapsed);
        long turn = elapsed / 5000;
        if (turn == 0) return new BrandTurn(chinese, false, elapsed);
        long phase = elapsed % 5000;
        boolean nextChinese = chinese ^ (turn % 2 == 1);
        // The website holds the outgoing word for 430 ms at the start of each swap.
        if (phase < 430) return new BrandTurn(!nextChinese, true, phase);
        return new BrandTurn(nextChinese, false, phase - 430);
    }

    static double fraction(long now, long start, int duration) {
        return Math.clamp((now - start) / (double) duration, 0, 1);
    }

    static double ease(double time, double x1, double y1, double x2, double y2) {
        double lower = 0;
        double upper = 1;
        for (int iteration = 0; iteration < 12; iteration++) {
            double trial = (lower + upper) / 2;
            if (curve(trial, x1, x2) < time) lower = trial;
            else upper = trial;
        }
        return time <= 0 || time >= 1 ? time : curve((lower + upper) / 2, y1, y2);
    }

    private static double curve(double t, double p1, double p2) {
        double complement = 1 - t;
        return (3 * complement * complement * p1 + 3 * complement * t * p2 + t * t) * t;
    }

    static final class ButtonMotion {
        final Transition color = new Transition();
        final Transition position = new Transition();
        final Transition hotspot = new Transition();
    }

    static final class Transition {
        private double from;
        private double target;
        private long start;

        double sample(long now, double next, int millis, double x1, double y1, double x2, double y2) {
            double current = from + (target - from) * ease(fraction(now, start, millis), x1, y1, x2, y2);
            if (next != target) {
                from = current;
                target = next;
                start = now;
            }
            return current;
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
