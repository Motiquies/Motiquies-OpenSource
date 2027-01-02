package org.motiquies.menus;

/** Bounds of the decoration only. Never moves, scales or clips the original hit targets. */
record VoiceBounds(int x, int y, int width, int height) {
    static VoiceBounds fit(int screenWidth, int screenHeight, int x, int y, int width, int height, boolean intro) {
        int sw = Math.max(0, screenWidth), sh = Math.max(0, screenHeight);
        // Onboarding wraps text at half the viewport width, but its device list is wider
        // at the smallest GUI scale. Fit the wider of the two in the same centred panel.
        if (intro && width < 248) {
            width = 248;
            x = (sw - width) / 2;
        }
        int pad = intro ? 10 : 4;
        int left = Math.clamp(x - pad, 0, sw);
        int right = Math.clamp(x + width + pad, left, sw);
        int top = Math.clamp(y - pad, 0, sh);
        int bottom = Math.clamp(y + height + pad, top, sh);
        return new VoiceBounds(left, top, right - left, bottom - top);
    }
}
