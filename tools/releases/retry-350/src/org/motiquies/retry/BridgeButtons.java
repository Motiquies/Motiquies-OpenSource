package org.motiquies.retry;

import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;

/** Only the 3.4.5 progress page has this pair. Leave mismatch details and other screens alone. */
final class BridgeButtons {
    final Screen screen;
    private final Button primary, back;
    private final int originalX, originalWidth;
    private boolean expanded;

    private BridgeButtons(Screen screen,Button primary,Button back) {
        this.screen=screen;
        this.primary=primary;
        this.back=back;
        originalX=primary.getX();
        originalWidth=primary.getWidth();
    }

    static BridgeButtons find(Screen screen) {
        for (var child:screen.children()) {
            if (!(child instanceof Button back) || !back.visible || !back.active) continue;
            String text=back.getMessage().getString();
            if (!text.equals("返回主菜单") && !text.equals("Main menu")) continue;
            for (var sibling:screen.children()) {
                if (sibling instanceof Button first && first.getY()==back.getY()
                        && first.getWidth()==back.getWidth() && first.getHeight()==back.getHeight()
                        && first.getX()+first.getWidth()+6==back.getX())
                    return new BridgeButtons(screen,first,back);
            }
        }
        return null;
    }

    void update() {
        // Keep Esc and the original navigation available on pause and on errors.
        boolean expand=Checkpoints.bridgeActive || Checkpoints.bridgeReady;
        if (expand==expanded) return;
        if (expand && screen.getFocused()==back) screen.setFocused(primary);
        back.active=back.visible=!expand;
        primary.setX(expand?originalX+3:originalX);
        primary.setWidth(expand?originalWidth*2:originalWidth);
        expanded=expand;
    }
}
