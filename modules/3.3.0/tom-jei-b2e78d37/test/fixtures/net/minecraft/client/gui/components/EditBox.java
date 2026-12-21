package net.minecraft.client.gui.components;

/** Headless boundary fixture; does not pretend to implement vanilla input handling. */
public class EditBox {
    private boolean focused;
    public int focusWrites;
    public boolean isFocused() { return focused; }
    public void setFocused(boolean value) { focused = value; focusWrites++; }
}
