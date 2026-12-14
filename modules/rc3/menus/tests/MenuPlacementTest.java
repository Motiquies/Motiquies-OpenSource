package org.motiquies.menus;

public final class MenuPlacementTest {
    public static void main(String[] args) {
        // GUI scale Auto commonly gives a viewport near 410 x 240. Crossing the
        // compact layout breakpoint must not collapse the title.
        int compactTitleHeight = MenuPlacement.wordmarkHeightLimit(410, 240);
        int wideTitleHeight = MenuPlacement.wordmarkHeightLimit(411, 240);
        if (wideTitleHeight < 48 || Math.abs(wideTitleHeight - compactTitleHeight) > 8) {
            throw new AssertionError("Auto GUI size loses the space for its title: "
                + compactTitleHeight + " -> " + wideTitleHeight);
        }
        int actionWidthLimit = ClientPlatform.ANDROID ? 220 : 210;
        if (MenuPlacement.actionsWidth(410) > actionWidthLimit) {
            throw new AssertionError("Auto GUI size leaves the action group too wide");
        }
        if (MenuPlacement.multiplayerActionsWidth(411) >= MenuPlacement.listWidth(411)
            || MenuPlacement.routeHeadingHeightLimit(411, 240, 23) < 45) {
            throw new AssertionError("Auto GUI size does not leave enough space for the routes heading");
        }
        verifyBrandTiming();
        int layouts = 0;
        for (int width : new int[] {320, 390, 410, 411, 419, 420, 427, 480, 640, 960, 1280, 1920}) {
            for (int height = 180; height <= 1080; height++) {
                int left = MenuPlacement.actionsLeft(width);
                int right = left + MenuPlacement.actionsWidth(width);
                int lastRow = MenuPlacement.isWide(width) && !ClientPlatform.ANDROID ? 3 : 2;
                int bottom = MenuPlacement.rowTop(width, height, lastRow)
                    + MenuPlacement.actionHeight(height);
                if (left < 8 || right > width - 8 || bottom >= height - MenuPlacement.TITLE_FOOTER) {
                    throw new AssertionError("Action panel exceeds safe area at " + width + "x" + height);
                }
                if (!MenuPlacement.isWide(width)) {
                    int estimatedBrandBottom = MenuPlacement.wordmarkTop(width, height)
                        + MenuPlacement.wordmarkHeightLimit(width, height);
                    if (estimatedBrandBottom >= MenuPlacement.actionTop(width, height)) {
                        throw new AssertionError("Action panel overlaps the wordmark at " + width + "x" + height);
                    }
                }
                layouts++;
            }
        }
        System.out.println("Title layout safely fits " + layouts + " window/GUI dimensions. Navigation timing passed.");
    }

    private static void verifyBrandTiming() {
        var initial = MenuMotion.navigationBrand(true, 80, false);
        var outgoing = MenuMotion.navigationBrand(true, 5100, false);
        var incoming = MenuMotion.navigationBrand(true, 5510, false);
        var reduced = MenuMotion.navigationBrand(true, 5100, true);
        if (!initial.chinese() || initial.leaving() || initial.progress(0) <= initial.progress(1) || initial.progress(3) != 0
            || !outgoing.chinese() || !outgoing.leaving() || outgoing.progress(0) <= outgoing.progress(3)
            || incoming.chinese() || incoming.leaving() || incoming.progress(0) <= incoming.progress(1) || incoming.progress(8) != 0
            || !reduced.chinese() || reduced.leaving() || reduced.progress(3) != 1) {
            throw new AssertionError("Navigation brand does not follow the website character timing");
        }
    }
}
