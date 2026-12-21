package net.minecraft.client.gui.screens;
public class Screen {
    public int superCalls,closes;
    public boolean superResult;
    public boolean keyPressed(int key,int scan,int mods){superCalls++;return superResult;}
    public boolean keyReleased(int key,int scan,int mods){return false;}
    public void afterKeyboardAction(){}
    public void onClose(){closes++;}
}
