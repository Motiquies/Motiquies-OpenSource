package net.minecraft.client.gui.components;
/** Explicit headless boundary, not a Minecraft text editing implementation. */
public class EditBox {
    public boolean focused=true, active=true, editable=true, consumeKey;
    public int keyCalls;
    public boolean isFocused(){return focused;}
    public boolean isActive(){return active;}
    public boolean canConsumeInput(){return focused&&active&&editable;}
    public boolean keyPressed(int key,int scan,int mods){keyCalls++;return consumeKey;}
    public void setFocused(boolean value){focused=value;}
}
