package org.motiquies.menus;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import org.joml.Matrix4f;

final class ThemeIcon {
    // Lucide's 24-unit Moon outline, centred and sampled from the SVG path.
    // See META-INF/licenses/lucide-theme-icons.txt.
    private static final float[] MOON_PATH = {
        8.985f, 0.486f, 8.833f, 1.721f, 8.512f, 2.923f, 8.028f, 4.070f,
        7.389f, 5.138f, 6.610f, 6.107f, 5.704f, 6.961f, 4.690f, 7.682f,
        3.586f, 8.257f, 2.413f, 8.673f, 1.194f, 8.922f, -0.048f, 9.001f,
        -1.289f, 8.909f, -2.505f, 8.648f, -3.674f, 8.220f, -4.772f, 7.634f,
        -5.779f, 6.903f, -6.675f, 6.040f, -7.445f, 5.062f, -8.073f, 3.988f,
        -8.546f, 2.837f, -8.854f, 1.631f, -8.993f, 0.394f, -8.962f, -0.850f,
        -8.761f, -2.078f, -8.390f, -3.266f, -7.859f, -4.391f, -7.177f, -5.432f,
        -6.359f, -6.370f, -5.420f, -7.186f, -4.378f, -7.866f, -3.251f, -8.394f,
        -2.062f, -8.762f, -0.834f, -8.961f, -0.011f, -8.372f, -0.559f, -7.257f,
        -0.904f, -6.063f, -0.995f, -4.823f, -0.830f, -3.591f, -0.414f, -2.419f,
        0.235f, -1.359f, 1.088f, -0.455f, 2.109f, 0.254f, 3.255f, 0.737f,
        4.475f, 0.974f, 5.718f, 0.955f, 6.931f, 0.679f, 8.060f, 0.159f,
    };
    private static final Stroke MOON = new Stroke(MOON_PATH, .78f);
    private static final Stroke SUN = new Stroke(sunCircle(), .71f);
    private static final Point[][] SUN_RAYS = sunRays();

    private ThemeIcon() {}

    static void draw(GuiGraphics graphics, int x, int y, boolean sun, int color) {
        graphics.flush();
        var pose = graphics.pose();
        pose.pushPose();
        pose.translate(x, y, 0);
        pose.scale(.68f, .68f, 1);
        var matrix = pose.last().pose();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        var mesh = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        (sun ? SUN : MOON).draw(mesh, matrix, color);
        if (sun) {
            for (Point[] ray : SUN_RAYS) {
                for (int i = 1; i < ray.length - 1; i++) {
                    quad(mesh, matrix, color, color, ray[0], ray[i], ray[i + 1], ray[i + 1]);
                }
            }
        }
        BufferUploader.drawWithShader(mesh.buildOrThrow());
        RenderSystem.disableBlend();
        pose.popPose();
    }

    private static float[] sunCircle() {
        float[] points = new float[64];
        for (int i = 0; i < points.length; i += 2) {
            double angle = Math.TAU * i / points.length;
            points[i] = 4 * (float) Math.cos(angle);
            points[i + 1] = 4 * (float) Math.sin(angle);
        }
        return points;
    }

    private static Point[][] sunRays() {
        Point[][] rays = new Point[8][14];
        for (int ray = 0; ray < rays.length; ray++) {
            double angle = ray * Math.TAU / rays.length;
            for (int i = 0; i < 7; i++) {
                double cap = Math.PI * i / 6;
                rays[ray][i] = polar(angle, 7.10f + .71f * (float) Math.sin(cap), .71f * (float) Math.cos(cap));
                rays[ray][i + 7] = polar(angle, 5.68f - .71f * (float) Math.sin(cap), -.71f * (float) Math.cos(cap));
            }
        }
        return rays;
    }

    private static Point polar(double angle, float radius, float offset) {
        float cos = (float) Math.cos(angle), sin = (float) Math.sin(angle);
        return new Point(radius * cos - offset * sin, radius * sin + offset * cos);
    }

    private static void quad(BufferBuilder mesh, Matrix4f matrix, int edgeA, int edgeB, Point a, Point b, Point c, Point d) {
        mesh.addVertex(matrix, a.x(), a.y(), 0).setColor(edgeA);
        mesh.addVertex(matrix, b.x(), b.y(), 0).setColor(edgeB);
        mesh.addVertex(matrix, c.x(), c.y(), 0).setColor(edgeB);
        mesh.addVertex(matrix, d.x(), d.y(), 0).setColor(edgeA);
    }

    private record Point(float x, float y) {}

    private static final class Stroke {
        private final Point[][] rails;

        Stroke(float[] path, float scale) {
            float core = scale - .17f;
            float fringe = scale + .17f;
            float[] offsets = {-fringe, -core, core, fringe};
            int size = path.length / 2;
            rails = new Point[offsets.length][size];
            for (int i = 0; i < size; i++) {
                int prev = ((i + size - 1) % size) * 2, next = ((i + 1) % size) * 2;
                float dx = path[next] - path[prev], dy = path[next + 1] - path[prev + 1];
                float length = (float) Math.hypot(dx, dy);
                for (int rail = 0; rail < offsets.length; rail++) {
                    float offset = offsets[rail] / length;
                    rails[rail][i] = new Point(path[i * 2] * scale - dy * offset, path[i * 2 + 1] * scale + dx * offset);
                }
            }
        }

        void draw(BufferBuilder mesh, Matrix4f matrix, int color) {
            int clear = color & 0x00ffffff;
            for (int i = 0; i < rails[0].length; i++) {
                int next = (i + 1) % rails[0].length;
                quad(mesh, matrix, clear, color, rails[0][i], rails[1][i], rails[1][next], rails[0][next]);
                quad(mesh, matrix, color, color, rails[1][i], rails[2][i], rails[2][next], rails[1][next]);
                quad(mesh, matrix, color, clear, rails[2][i], rails[3][i], rails[3][next], rails[2][next]);
            }
        }
    }
}
