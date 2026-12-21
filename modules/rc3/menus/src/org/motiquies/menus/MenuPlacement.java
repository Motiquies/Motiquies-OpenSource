package org.motiquies.menus;

final class MenuPlacement {
    static final int TITLE_FOOTER = 22;
    static final int ACTION_HEIGHT = 21;
    static final int ACTION_GAP = 7;

    private MenuPlacement() {
    }

    static boolean isWide(int width) {
        return width > 410;
    }

    static int gutter(int width) {
        return Math.clamp(Math.round(width * .06f), 10, 60);
    }

    static int actionsWidth(int width) {
        int desired = Math.min(220, Math.round(width * (ClientPlatform.ANDROID ? .52f : .44f)));
        int available = width - gutter(width) * 2 - (isWide(width) || ClientPlatform.ANDROID ? 10 : 106);
        return Math.min(desired, available);
    }

    static int actionsLeft(int width) {
        return gutter(width) + 10;
    }

    static int actionTop(int width, int height) {
        return actionStackTop(height, isWide(width) && !ClientPlatform.ANDROID ? 4 : 3);
    }

    private static int actionStackTop(int height, int rows) {
        int bottom = Math.clamp(Math.round(height * .13f), 46, 75);
        return height - bottom - actionHeight(height) * rows - ACTION_GAP * (rows - 1);
    }

    static int actionHeight(int height) {
        return Math.clamp(Math.round(height * .07f), 14, ACTION_HEIGHT);
    }

    static int rowTop(int width, int height, int row) {
        return actionTop(width, height) + row * (actionHeight(height) + ACTION_GAP);
    }

    static int wordmarkTop(int width, int height) {
        return Math.clamp(Math.round(height * .14f), titleBannerHeight(width) + 5, 74);
    }

    static int titleBannerHeight(int width) {
        return Math.clamp(Math.round(width * .055f), 27, 32);
    }

    static int wordmarkHeightLimit(int width, int height) {
        // Reserve the same title space on either side of the desktop's fourth-row breakpoint.
        int panelTop = actionStackTop(height, ClientPlatform.ANDROID ? 3 : 4);
        return Math.max(10, panelTop - wordmarkTop(width, height) - 12);
    }

    static double homeWordmarkScale(int width, int height, int artworkHeight) {
        return Math.min(Math.min(width / 1080.0, .65), wordmarkHeightLimit(width, height) / (double) artworkHeight);
    }

    static int listWidth(int width) {
        return Math.min(width - routeGutter(width) * 2, 318);
    }

    static int multiplayerActionsWidth(int width) {
        return Math.min(listWidth(width), Math.clamp(Math.round(width * .58f), 174, 270));
    }

    static int routeGutter(int width) {
        return gutter(width) + 5;
    }

    static int multiplayerButtonsTop(int width, int height) {
        return height - TITLE_FOOTER - 2 * actionHeight(height) - ACTION_GAP - (isWide(width) ? 8 : 4);
    }

    static int routeHeadingHeightLimit(int width, int height, int captionSpace) {
        int available = multiplayerButtonsTop(width, height) - wordmarkTop(width, height) - captionSpace - 43;
        return Math.max(12, Math.min(available, Math.min(96, Math.round(height * .23f))));
    }

    static int listTop(int width, int height, int headingBottom) {
        return Math.min(headingBottom + (isWide(width) ? 19 : 14), multiplayerButtonsTop(width, height) - 33);
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/menus
 * Purpose, provenance and license terms: see modules/rc3/menus/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
