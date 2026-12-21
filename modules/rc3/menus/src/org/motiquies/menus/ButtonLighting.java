package org.motiquies.menus;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import org.joml.Matrix4f;

final class ButtonLighting {
    private static final float[] DISTANCE = {0, .24f, .50f, .75f, 1};
    private static final double[] INTENSITY = {1, .61, .25, .06, 0};

    private record Edge(float x, float y, float normalX, float normalY) {}

    private ButtonLighting() {}

    static void shadow(GuiGraphics graphics, int x, int y, int width, int height, int color, double strength, boolean pressed) {
        if (strength <= .01) return;
        int offset = pressed ? 2 : 4;
        graphics.fillGradient(x, y + height, x + width, y + height + offset,
            WebsiteScene.alpha(color, strength * .88), WebsiteScene.alpha(color, strength));
        draw(graphics, x, y + offset, width, height, pressed ? 6 : 10, color, strength, null);
    }

    static void pointer(GuiGraphics graphics, int x, int y, int width, int height,
                        int mouseX, int mouseY, int color, double strength) {
        if (strength <= .01) return;
        float horizontal = Math.clamp(mouseX, x, x + width);
        float vertical = Math.clamp(mouseY, y, y + height);
        List<Edge> candidates = List.of(new Edge(horizontal, y, 0, -1), new Edge(x + width, vertical, 1, 0),
            new Edge(horizontal, y + height, 0, 1), new Edge(x, vertical, -1, 0));
        Edge nearest = candidates.getFirst();
        double minimum = Double.MAX_VALUE;
        for (Edge candidate : candidates) {
            double distance = Math.hypot(mouseX - candidate.x(), mouseY - candidate.y());
            if (distance < minimum) {
                minimum = distance;
                nearest = candidate;
            }
        }
        draw(graphics, x, y, width, height, 7, color, strength, nearest);
    }

    private static void draw(GuiGraphics graphics, int x, int y, int width, int height, float radius,
                             int color, double strength, Edge nearest) {
        var edges = new ArrayList<Edge>();
        perimeter(edges, x, y, x + width, y, 0, -1);
        curve(edges, x + width, y, -90);
        perimeter(edges, x + width, y, x + width, y + height, 1, 0);
        curve(edges, x + width, y + height, 0);
        perimeter(edges, x + width, y + height, x, y + height, 0, 1);
        curve(edges, x, y + height, 90);
        perimeter(edges, x, y + height, x, y, -1, 0);
        curve(edges, x, y, 180);

        graphics.flush();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        var pose = graphics.pose().last().pose();
        var mesh = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        for (int i = 0; i < edges.size(); i++) {
            Edge a = edges.get(i), b = edges.get((i + 1) % edges.size());
            drawSegment(mesh, pose, a, b, radius, color, strength, nearest);
        }
        BufferUploader.drawWithShader(mesh.buildOrThrow());
    }

    private static void drawSegment(BufferBuilder mesh, Matrix4f pose, Edge a, Edge b, float radius,
                                    int color, double strength, Edge nearest) {
        double aStrength = strength * proximity(a, nearest), bStrength = strength * proximity(b, nearest);
        for (int i = 0; i < DISTANCE.length - 1; i++) {
            vertex(mesh, pose, a, radius, i, color, aStrength);
            vertex(mesh, pose, b, radius, i, color, bStrength);
            vertex(mesh, pose, b, radius, i + 1, color, bStrength);
            vertex(mesh, pose, a, radius, i + 1, color, aStrength);
        }
    }

    private static double proximity(Edge point, Edge nearest) {
        if (nearest == null) return 1;
        double distance = Math.hypot(point.x() - nearest.x(), point.y() - nearest.y()) / 30;
        double remaining = 1 - Math.clamp(distance, 0, 1);
        return remaining * remaining;
    }

    private static void vertex(BufferBuilder mesh, Matrix4f pose, Edge edge, float radius,
                               int level, int color, double strength) {
        float distance = radius * DISTANCE[level];
        mesh.addVertex(pose, edge.x() + edge.normalX() * distance, edge.y() + edge.normalY() * distance, 0)
            .setColor(WebsiteScene.alpha(color, strength * INTENSITY[level]));
    }

    private static void perimeter(List<Edge> edges, int x, int y, int endX, int endY, float nx, float ny) {
        int steps = Math.max(1, (Math.abs(endX - x) + Math.abs(endY - y)) / 6);
        for (int step = 0; step <= steps; step++) {
            float t = step / (float) steps;
            edges.add(new Edge(x + (endX - x) * t, y + (endY - y) * t, nx, ny));
        }
    }

    private static void curve(List<Edge> edges, int x, int y, int from) {
        for (int offset = 15; offset < 90; offset += 15) {
            double angle = Math.toRadians(from + offset);
            edges.add(new Edge(x, y, (float) Math.cos(angle), (float) Math.sin(angle)));
        }
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
