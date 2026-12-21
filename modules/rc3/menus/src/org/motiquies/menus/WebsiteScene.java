package org.motiquies.menus;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.math.Axis;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.Font;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;

final class WebsiteScene {
    static final Skin LIGHT = new Skin(0xfffdfdfd, 0xfff8fbfb, 0xff232f34, 0xff60757a, 0xff27575c,
        0xffc8f7f7, 0xff45e0e1, 0xffffedc9, 0xff2ebabc, 0xff24b9d2, 0xff438cff, 0xffe5f5f6, 0xffb7dfe0);
    static final Skin DARK = new Skin(0xff0e1013, 0xff151a1e, 0xffe9edf0, 0xffbcc9ce, 0xffc3e4e7,
        0xff36525e, 0xff43c3c4, 0xff667b9f, 0xff25848b, 0xff277f9c, 0xff497aba, 0xff253239, 0xff40676b);

    record Skin(int paper, int header, int ink, int muted, int control,
                int pale, int sunlight, int warm, int aqua, int middle, int blue, int selection, int line) {
    }

    record Artwork(ResourceLocation texture, int width, int height) {
        Artwork(String name, int width, int height) {
            this(ResourceLocation.fromNamespaceAndPath("motiquies_menus", "textures/gui/" + name + ".png"), width, height);
        }
    }

    private static final Artwork CURSOR = new Artwork("cursor", 128, 128);
    private static final Artwork BUTTON_CURSOR = new Artwork("button_cursor", 96, 96);
    private static final Artwork RIPPLE = new Artwork("ripple", 128, 128);
    private static final Artwork LOWER = new Artwork("lower", 192, 64);
    private static final Artwork LOWER_COLOR = new Artwork("lower_color", 192, 64);
    private static final Artwork WARM = new Artwork("warm", 96, 48);
    private static final Artwork HOME_ZH = new Artwork("title_home_zh", 529, 203);
    private static final Artwork HOME_EN = new Artwork("title_home_en", 413, 140);
    private static final Artwork ROUTES_ZH = new Artwork("title_routes_zh", 529, 126);
    private static final Artwork ROUTES_EN = new Artwork("title_routes_en", 640, 72);
    private static final Artwork NAV_ZH = new Artwork("nav_zh", 77, 19);
    private static final Artwork NAV_EN = new Artwork("nav_en", 88, 17);
    // Boundaries between characters in the approved navigation wordmark textures.
    private static final int[] NAV_ZH_GLYPHS = {0, 18, 38, 56, 77};
    private static final int[] NAV_EN_GLYPHS = {0, 17, 27, 35, 39, 51, 62, 66, 77, 88};

    record BrandFrame(boolean chinese, double opacity, double lift) {}

    private WebsiteScene() {
    }

    static void draw(GuiGraphics graphics, int width, int height, boolean home, boolean chinese, Skin skin,
                     MenuMotion motion, long now, boolean reduced) {
        int header = MenuPlacement.titleBannerHeight(width);
        int sceneHeight = height - header;
        boolean wide = MenuPlacement.isWide(width);
        double entrance = reduced ? 1 : MenuMotion.fraction(now, motion.began, 1600);
        double intro = entranceEase(entrance);
        float scale = Math.min(width / 640f, sceneHeight / 360f);
        double opacity = entrance <= .2 ? .72 * entranceEase(entrance / .2)
            : .72 + .28 * entranceEase((entrance - .2) / .8);
        graphics.fill(0, 0, width, height, skin.paper());
        graphics.enableScissor(0, header, width, height);
        image(graphics, WARM, Math.round(width * .78f), header + Math.round(sceneHeight * .58f),
            Math.round(width * .42f), Math.round(sceneHeight * .66f), skin.warm(), opacity);

        int lowerHeight = wide ? Math.round(46 * scale) : Math.clamp(Math.round(46 * scale), 14, 42);
        int lowerX = (int) Math.round(width * .375 + motion.x * 2 * scale);
        int lowerY = height - lowerHeight - 2 - (int) Math.round(motion.lift * scale);
        int lowerWidth = (int) (width * .65);
        image(graphics, LOWER_COLOR, lowerX, lowerY, lowerWidth, lowerHeight + 3, skin.sunlight(), opacity);
        image(graphics, LOWER, lowerX, lowerY, lowerWidth, lowerHeight + 3, skin.pale(), opacity);

        drawDiagonal(graphics, width, height, header, motion, opacity, scale, wide, skin);
        if (skin == LIGHT && !reduced && motion.opacity > .005) {
            int diameter = Math.max(1, Math.round(180 * scale));
            image(graphics, CURSOR, (int) ((motion.x + 1) * width / 2 - diameter / 2f),
                (int) ((motion.y + 1) * height / 2 - diameter / 2f), diameter, diameter, 0xffffffff,
                motion.opacity * opacity);
        }
        if (intro < 1) {
            reveal(graphics, width, height, header, intro, skin.paper());
        }
        if (!reduced) {
            for (var ripple : motion.ripples) {
                double t = MenuMotion.fraction(now, ripple.began(), 650);
                double progress = MenuMotion.ease(t, .2, .7, .25, 1);
                int diameter = Math.max(1, (int) (26 * scale * (.35 + .87 * progress)));
                double fade = t < .55 ? .9 - t * .4 / .55 : .5 * (1 - t) / .45;
                image(graphics, RIPPLE, ripple.x() - diameter / 2,
                    ripple.y() - diameter / 2 + (int) ((4 - 15 * progress) * scale),
                    diameter, diameter, 0xffffffff, fade);
            }
        }
        graphics.disableScissor();
        graphics.fill(0, 0, width, header, skin.paper());
        graphics.fill(0, header - 1, width, header, alpha(skin.ink(), .14));

        if (!home) return;
        drawHomeTitle(graphics, width, height, chinese, skin, motion, now, reduced, scale);
    }

    private static void drawDiagonal(GuiGraphics graphics, int width, int height, int header, MenuMotion motion,
                                     double opacity, float scale, boolean wide, Skin skin) {
        int sceneHeight = height - header;
        double angle = Math.toDegrees(Math.atan2(sceneHeight * .66, width))
            + motion.x * .3 + motion.y * .12 + motion.lift * .12;
        float bandScale = (float) (1 + motion.y * .003 + motion.lift * .0015);
        int bandHeight = wide ? Math.round(54.5f * scale) : Math.clamp(Math.round(54.5f * scale), 17, 46);
        int halfLength = (int) Math.ceil(Math.max(width * 1.3, width + height * .6) / 2);
        float reach = width * (wide ? .56f : .84f);
        int bandY = -bandHeight / 2;
        var pose = graphics.pose();
        pose.pushPose();
        pose.translate(width / 2f, header + sceneHeight / 2f, 0);
        pose.mulPose(Axis.ZP.rotationDegrees((float) angle));
        pose.scale(bandScale, bandScale, 1);
        int leftStop = Math.round(-reach), leftPale = Math.round(-reach * .55f);
        int rightCyan = Math.round(reach * .88f), rightWarm = Math.round(reach * 1.15f);
        int pale = alpha(skin.pale(), opacity * .28);
        int cyan = alpha(skin.sunlight(), opacity * .28);
        int saturated = alpha(skin.sunlight(), opacity * .62);
        int warm = alpha(mix(skin.sunlight(), skin.warm(), .26), opacity);
        horizontal(graphics, leftStop, bandY, leftPale, bandY + bandHeight, alpha(skin.pale(), 0), pale);
        horizontal(graphics, leftPale, bandY, 0, bandY + bandHeight, pale, cyan);
        horizontal(graphics, 0, bandY, rightCyan, bandY + bandHeight, cyan, saturated);
        horizontal(graphics, rightCyan, bandY, rightWarm, bandY + bandHeight, saturated, warm);
        if (halfLength > rightWarm) {
            graphics.fill(rightWarm, bandY, halfLength, bandY + bandHeight, warm);
        }
        pose.popPose();
    }

    private static void drawHomeTitle(GuiGraphics graphics, int width, int height, boolean chinese, Skin skin,
                                      MenuMotion motion, long now, boolean reduced, float scale) {
        BrandFrame frame = brand(chinese, now - motion.began, reduced);
        Artwork artwork = frame.chinese() ? HOME_ZH : HOME_EN;
        double artworkScale = MenuPlacement.homeWordmarkScale(width, height, artwork.height());
        int copyWidth = (int) Math.round(artwork.width() * artworkScale);
        int copyHeight = (int) Math.round(artwork.height() * artworkScale);
        int copyX = width - MenuPlacement.gutter(width) - copyWidth;
        int copyY = MenuPlacement.wordmarkTop(width, height) + (frame.chinese() ? 0 : 5);
        copyX += (int) Math.round((motion.x * 9 - motion.lift) * scale);
        copyY += (int) Math.round((motion.y * 7 - motion.lift * 5) * scale);
        copyY += (int) Math.round(frame.lift() * 8);
        float cursorX = (float) ((motion.x + 1) * width / 2);
        float cursorY = (float) ((motion.y + 1) * height / 2);
        float glowRadius = 56 * Math.max(.7f, scale);
        if (!reduced && frame.opacity() >= .999 && motion.opacity > .01
            && cursorX > copyX - glowRadius && cursorX < copyX + copyWidth + glowRadius
            && cursorY > copyY - glowRadius && cursorY < copyY + copyHeight + glowRadius) {
            wordmarkGlow(graphics, artwork, copyX, copyY, copyWidth, copyHeight,
                cursorX, cursorY, glowRadius, skin, motion.opacity);
        } else {
            image(graphics, artwork, copyX, copyY, copyWidth, copyHeight, skin.ink(), frame.opacity());
        }
    }

    static void drawBrand(GuiGraphics graphics, int width, boolean chinese, Skin skin, MenuMotion motion, long now,
                          boolean reduced) {
        var turn = MenuMotion.navigationBrand(chinese, now - motion.began, reduced);
        Artwork artwork = turn.chinese() ? NAV_ZH : NAV_EN;
        int[] boundaries = turn.chinese() ? NAV_ZH_GLYPHS : NAV_EN_GLYPHS;
        int height = Math.round(artwork.height() / 2f);
        int x = Math.clamp(Math.round(width * .04f), 10, 44);
        int y = (MenuPlacement.titleBannerHeight(width) - height) / 2;
        if (!turn.leaving() && turn.progress(boundaries.length - 2) == 1) {
            image(graphics, artwork, x, y, Math.round(artwork.width() / 2f), height, skin.ink(), 1);
            return;
        }
        graphics.enableScissor(x, y - 2, x + 56, y + height + 2);
        var pose = graphics.pose();
        pose.pushPose();
        pose.translate(x, y, 0);
        pose.scale(.5f, (float) height / artwork.height(), 1);
        for (int glyph = 0; glyph < boundaries.length - 1; glyph++) {
            double progress = turn.progress(glyph);
            double opacity = turn.leaving() ? 1 - progress : progress;
            double lift = turn.leaving() ? -progress : 1 - progress;
            int offset = (int) Math.round(lift * artwork.height() * 1.05);
            int start = boundaries[glyph], glyphWidth = boundaries[glyph + 1] - start;
            imageRegion(graphics, artwork, start, offset, glyphWidth, artwork.height(), start, glyphWidth,
                skin.ink(), opacity);
        }
        pose.popPose();
        graphics.disableScissor();
    }

    static BrandFrame brand(boolean chinese, long elapsed, boolean reduced) {
        if (reduced) return new BrandFrame(chinese, 1, 0);
        elapsed = Math.max(0, elapsed);
        long turn = elapsed / 5000;
        long phase = elapsed % 5000;
        if (turn == 0) return new BrandFrame(chinese, 1, 0);
        boolean latest = chinese ^ (turn % 2 == 1);
        if (phase < 430) {
            double exit = MenuMotion.ease(Math.clamp(phase / 320.0, 0, 1), .2, .78, .18, 1);
            return new BrandFrame(!latest, 1 - exit, -exit);
        }
        double enter = MenuMotion.ease(Math.clamp((phase - 430) / 480.0, 0, 1), .2, .78, .18, 1);
        return new BrandFrame(latest, enter, 1 - enter);
    }

    static void heroLabel(GuiGraphics graphics, Font font, int width, int height, Component headline,
                          Component subtitle, Skin skin) {
        int right = width - MenuPlacement.gutter(width);
        int top = MenuPlacement.wordmarkTop(width, height);
        float titleScale = Math.min(height < 224 ? 2.25f : 3.4f,
            (width - MenuPlacement.gutter(width) * 2) / (float) Math.max(1, font.width(headline)));
        var pose = graphics.pose();
        pose.pushPose();
        pose.translate(right, top, 0);
        pose.scale(titleScale, titleScale, 1);
        graphics.drawString(font, headline, -font.width(headline), 0, skin.ink(), false);
        pose.popPose();

        float captionScale = height < 224 ? 1f : 1.25f;
        int textWidth = (int) ((width - MenuPlacement.gutter(width) * 2) / captionScale);
        drawCaption(graphics, font, subtitle, right, top + (int) (font.lineHeight * titleScale) + 6,
            captionScale, textWidth, skin);
    }

    static int routesHeading(GuiGraphics graphics, Font font, int width, int height, Component title,
                             Component subtitle, Skin skin) {
        return routesHeading(graphics, font, width, height, title, subtitle, skin, null);
    }

    static int routesHeading(GuiGraphics graphics, Font font, int width, int height, Component title,
                             Component subtitle, Skin skin, MenuMotion motion) {
        boolean wide = MenuPlacement.isWide(width);
        int gutter = MenuPlacement.gutter(width);
        boolean english = title.getString().equals("Choose a route");
        int top = MenuPlacement.wordmarkTop(width, height) + (english ? 5 : 0);
        float captionScale = height < 224 ? 1f : 1.25f;
        int textWidth = (int) ((width - gutter * 2) / captionScale);
        int lineHeight = (int) (font.lineHeight * captionScale) + 2;
        int lines = font.split(subtitle, textWidth).size();
        int captionGap = wide ? 8 : 5;
        int homeHeight = (int) Math.round(MenuPlacement.homeWordmarkScale(width, height,
            english ? HOME_EN.height() : HOME_ZH.height()) * (english ? 77 : 127));
        int maxHeight = Math.min(homeHeight, MenuPlacement.routeHeadingHeightLimit(width, height, lines * lineHeight + captionGap));
        Artwork artwork = switch (title.getString()) {
            case "选择线路" -> ROUTES_ZH;
            case "Choose a route" -> ROUTES_EN;
            default -> null;
        };
        // Paint depth only. Leave the returned list anchor unchanged so input and focus remain stable.
        if (graphics != null && motion != null) {
            float depth = Math.clamp(width / 640f, .65f, 1.15f);
            graphics.pose().pushPose();
            graphics.pose().translate((float) ((motion.x * 8 - motion.lift) * depth),
                (float) ((motion.y * 5 - motion.lift * 3) * depth), 0);
        }
        int titleHeight;
        if (artwork != null) {
            double scale = Math.min(maxHeight / (double) artwork.height(), (width - gutter * 2) / (double) artwork.width());
            int titleWidth = (int) Math.round(artwork.width() * scale);
            titleHeight = (int) Math.round(artwork.height() * scale);
            if (graphics != null) image(graphics, artwork, width - gutter - titleWidth, top,
                titleWidth, titleHeight, skin.ink(), 1);
        } else {
            float textScale = Math.min(maxHeight / (float) font.lineHeight,
                Math.min(6f, (width - gutter * 2) / (float) Math.max(1, font.width(title))));
            titleHeight = (int) (font.lineHeight * textScale);
            if (graphics != null) {
                var pose = graphics.pose();
                pose.pushPose();
                pose.translate(width - gutter, top, 0);
                pose.scale(textScale, textScale, 1);
                graphics.drawString(font, title, -font.width(title), 0, skin.ink(), false);
                pose.popPose();
            }
        }
        int captionY = top + titleHeight + captionGap;
        if (graphics != null) drawCaption(graphics, font, subtitle, width - gutter, captionY, captionScale, textWidth, skin);
        if (graphics != null && motion != null) graphics.pose().popPose();
        return captionY + lineHeight * lines;
    }

    private static void drawCaption(GuiGraphics graphics, Font font, Component subtitle, int right, int y,
                                    float captionScale, int textWidth, Skin skin) {
        var pose = graphics.pose();
        for (var line : font.split(subtitle, textWidth)) {
            pose.pushPose();
            pose.translate(right, y, 0);
            pose.scale(captionScale, captionScale, 1);
            graphics.drawString(font, line, -font.width(line), 0, skin.control(), false);
            pose.popPose();
            y += (int) (font.lineHeight * captionScale) + 2;
        }
    }

    private static void reveal(GuiGraphics graphics, int width, int height, int top, double progress, int paper) {
        double radius = 1.5 * Math.hypot(width, height - top) / Math.sqrt(2) * progress;
        for (int right = width; right > 0; right -= 3) {
            int left = Math.max(0, right - 3);
            double offset = width - (left + right) / 2.0;
            double reach = Math.sqrt(Math.max(0, radius * radius - offset * offset));
            int edge = Math.clamp(height - (int) reach, top, height);
            if (edge > top) graphics.fill(left, top, right, edge, paper);
        }
    }

    private static double entranceEase(double time) {
        return MenuMotion.ease(time, .2, .76, .22, 1);
    }

    static void buttonGradient(GuiGraphics graphics, int x, int y, int width, int height, int visibleHeight, Skin skin) {
        double length = width + height * .7002;
        for (int row = 0; row < visibleHeight; row++) {
            double start = (row + .5) * .7002;
            int middle = Math.clamp((int) Math.round(length * .52 - start), 1, width - 1);
            horizontal(graphics, x, y + row, x + middle, y + row + 1,
                mix(skin.aqua(), skin.middle(), start / (length * .52)), skin.middle());
            horizontal(graphics, x + middle, y + row, x + width, y + row + 1, skin.middle(),
                mix(skin.middle(), skin.blue(), ((start + width) / length - .52) / .48));
        }
    }

    private static void wordmarkGlow(GuiGraphics graphics, Artwork artwork, int x, int y, int width, int height,
                                     float cursorX, float cursorY, float radius, Skin skin, double opacity) {
        graphics.flush();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.setShaderTexture(0, artwork.texture());
        var matrix = graphics.pose().last().pose();
        var mesh = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        int columns = Math.max(1, width / 12);
        int rows = Math.max(1, height / 12);
        int[][] color = new int[rows + 1][columns + 1];
        for (int row = 0; row <= rows; row++) {
            for (int column = 0; column <= columns; column++) {
                double distance = Math.hypot(x + width * column / (float) columns - cursorX,
                    y + height * row / (float) rows - cursorY);
                double amount = Math.max(0, 1 - distance / (radius * .7)) * opacity;
                color[row][column] = mix(skin.ink(), skin.sunlight(), amount * .85);
            }
        }
        for (int row = 0; row < rows; row++) {
            float v1 = row / (float) rows, v2 = (row + 1) / (float) rows;
            for (int column = 0; column < columns; column++) {
                float u1 = column / (float) columns, u2 = (column + 1) / (float) columns;
                mesh.addVertex(matrix, x + u1 * width, y + v1 * height, 0).setUv(u1, v1).setColor(color[row][column]);
                mesh.addVertex(matrix, x + u1 * width, y + v2 * height, 0).setUv(u1, v2).setColor(color[row + 1][column]);
                mesh.addVertex(matrix, x + u2 * width, y + v2 * height, 0).setUv(u2, v2).setColor(color[row + 1][column + 1]);
                mesh.addVertex(matrix, x + u2 * width, y + v1 * height, 0).setUv(u2, v1).setColor(color[row][column + 1]);
            }
        }
        BufferUploader.drawWithShader(mesh.buildOrThrow());
    }

    static void buttonSpot(GuiGraphics graphics, int x, int y, double opacity) {
        image(graphics, BUTTON_CURSOR, x - 36, y - 36, 72, 72, 0xffffffff, opacity);
    }

    static void horizontal(GuiGraphics graphics, int x1, int y1, int x2, int y2, int from, int to) {
        var pose = graphics.pose();
        pose.pushPose();
        pose.translate(x1, y2, 0);
        pose.mulPose(Axis.ZP.rotationDegrees(-90));
        graphics.fillGradient(0, 0, y2 - y1, x2 - x1, from, to);
        pose.popPose();
    }

    static int alpha(int color, double opacity) {
        return (color & 0x00ffffff) | ((int) Math.round(255 * Math.clamp(opacity, 0, 1)) << 24);
    }

    static int mix(int a, int b, double ratio) {
        ratio = Math.clamp(ratio, 0, 1);
        int color = 0xff000000;
        for (int shift = 0; shift < 24; shift += 8) {
            int left = (a >> shift) & 255;
            int right = (b >> shift) & 255;
            color |= (int) Math.round(left + (right - left) * ratio) << shift;
        }
        return color;
    }

    private static void image(GuiGraphics graphics, Artwork artwork, int x, int y, int width, int height,
                              int color, double opacity) {
        imageRegion(graphics, artwork, x, y, width, height, 0, artwork.width(), color, opacity);
    }

    private static void imageRegion(GuiGraphics graphics, Artwork artwork, int x, int y, int width, int height,
                                    int sourceX, int sourceWidth, int color, double opacity) {
        if (width <= 0 || height <= 0 || opacity <= .001) return;
        graphics.flush();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        graphics.setColor(((color >> 16) & 255) / 255f, ((color >> 8) & 255) / 255f,
            (color & 255) / 255f, (float) opacity);
        graphics.blit(artwork.texture(), x, y, width, height, sourceX, 0f, sourceWidth, artwork.height(),
            artwork.width(), artwork.height());
        graphics.setColor(1, 1, 1, 1);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
