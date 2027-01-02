package org.motiquies.qa;

import com.zfwear.jadeliquid.JadeLiquidConfig;
import com.zfwear.jadeliquid.motion.MotionController;
import snownee.jade.api.ui.TooltipRect;
import snownee.jade.api.ui.IBoxElement;
import snownee.jade.overlay.OverlayRenderer;

import java.lang.reflect.Method;
import java.lang.reflect.Field;
import net.minecraft.client.gui.GuiGraphics;

/**
 * Exercise the real beforeRender/afterRender code from each locked JAR. The game window,
 * live config and exported Jade alpha float are tiny local stand-ins. A preview is modelled
 * with a non-null Minecraft.screen. No launcher settings, world or real rendering are used.
 */
public final class AlphaProbe {
    private static final float[] ALPHAS = { 1.0f, 0.9f, 0.42f, 0.05f, 0.0f };
    private static final MotionController MOTION = MotionController.INSTANCE;
    private static final TooltipRect RECT = new TooltipRect();
    private static final IBoxElement ROOT = new IBoxElement() {};
    private static final GuiGraphics BUFFER = new GuiGraphics();
    private static final GuiGraphics OTHER = new GuiGraphics();
    private static final float EFFECT = 0.375f;
    private static final float EXTERNAL = 0.875f;
    private static final IllegalStateException SIMULATED = new IllegalStateException("display failure");

    private static void require(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
    }

    private static void unchanged(String label, float expected) {
        require(Float.compare(OverlayRenderer.alpha, expected) == 0,
                label + " alpha was " + expected + " now " + OverlayRenderer.alpha);
    }

    private static void passive(String mode, float expected, boolean enabled) {
        JadeLiquidConfig.ENABLED.set(enabled);
        OverlayRenderer.alpha = expected;
        require(!MOTION.beforeRender(ROOT, RECT, BUFFER, null), mode + " intercepted base overlay");
        unchanged(mode + " before", expected);
        draw(BUFFER, expected, 0, false, false);
        MOTION.afterRender(ROOT, RECT, BUFFER, null);
        unchanged(mode + " after", expected);
    }

    private static void draw(GuiGraphics graphics, float expected, int depth, boolean fail, boolean overwrite) {
        int[] calls = { 0 };
        boolean caught = false;
        try {
            MOTION.drawCurrent(ROOT, graphics, 1f, 2f, 30f, 40f, args -> {
                calls[0]++;
                require(args.length == 6 && args[0] == ROOT && args[1] == graphics
                        && (float) args[2] == 1f && (float) args[3] == 2f
                        && (float) args[4] == 30f && (float) args[5] == 40f, "wrong draw arguments");
                unchanged("during draw", expected);
                require(graphics.pose().depth == depth, "active stack mismatch");
                if (overwrite) OverlayRenderer.alpha = EXTERNAL;
                if (fail) throw SIMULATED;
                return null;
            });
        } catch (IllegalStateException e) {
            if (e != SIMULATED) throw e;
            caught = true;
        }
        require(calls[0] == 1 && caught == fail && graphics.pose().depth == 0, "original draw or pose mismatch");
    }

    private static void plan(Method apply, float alpha, boolean transform) throws Exception {
        JadeLiquidConfig.ENABLED.set(true);
        OverlayRenderer.alpha = alpha;
        apply.invoke(MOTION, BUFFER, RECT, EFFECT, transform ? 0.95f : 1.0f, transform ? 4f : 0f);
        require(BUFFER.pose().depth == 0, "pose changed before actual draw");
        unchanged("planning", alpha);
    }

    public static void main(String[] args) throws Exception {
        Field failed = MotionController.class.getDeclaredField("failed");
        failed.setAccessible(true);
        Method apply = MotionController.class.getDeclaredMethod("apply",
                GuiGraphics.class, TooltipRect.class, float.class, float.class, float.class);
        apply.setAccessible(true);
        for (float alpha : ALPHAS) passive("off", alpha, false);
        for (float alpha : ALPHAS) passive("preview", alpha, true);
        require(!failed.getBoolean(MOTION), "Unexpected exception in preview path");
        for (float alpha : ALPHAS) {
            for (boolean transform : new boolean[] {false, true}) {
                plan(apply, alpha, transform);
                draw(BUFFER, EFFECT, transform ? 1 : 0, false, false);
                unchanged("normal draw", alpha);
                MOTION.afterRender(ROOT, RECT, BUFFER, null);
                unchanged("after normal draw", alpha);
            }

            OverlayRenderer.alpha = EXTERNAL;
            MOTION.afterRender(ROOT, RECT, BUFFER, null);
            unchanged("unpaired callback", EXTERNAL);

            plan(apply, alpha, true);
            draw(BUFFER, EFFECT, 1, true, false);
            unchanged("throw", alpha);

            plan(apply, alpha, true);
            draw(BUFFER, EFFECT, 1, false, true);
            MOTION.afterRender(ROOT, RECT, BUFFER, null);
            unchanged("external write", EXTERNAL);

            plan(apply, alpha, true);
            JadeLiquidConfig.ENABLED.set(false);
            draw(BUFFER, alpha, 0, false, false);
            unchanged("off while queued", alpha);

            plan(apply, alpha, true);
            draw(OTHER, alpha, 0, false, false);
            draw(BUFFER, alpha, 0, false, false);
            unchanged("other graphics", alpha);

            plan(apply, alpha, true);
            // Another mod cancels, so neither the draw nor afterRender runs.
            passive("preview after cancellation", alpha, true);
            passive("off after animation", 1f - alpha, false);
        }
        failed.setBoolean(MOTION, true);
        for (float alpha : ALPHAS) passive("fallback", alpha, true);
        System.out.println("PASS 5 alpha values x 12 cases including canceled, failed, external write and pose cleanup");
    }

    private AlphaProbe() {}
}
