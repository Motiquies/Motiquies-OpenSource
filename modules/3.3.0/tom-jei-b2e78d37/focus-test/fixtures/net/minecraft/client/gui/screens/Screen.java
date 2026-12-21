package net.minecraft.client.gui.screens;
public class Screen {
    public int superCalls,closes;
    public boolean superResult;
    public boolean keyPressed(int key,int scan,int mods){superCalls++;return superResult;}
    public boolean keyReleased(int key,int scan,int mods){return false;}
    public void afterKeyboardAction(){}
    public void onClose(){closes++;}
}

/*
 * Motiquies Open Source component source: modules/3.3.0/tom-jei-b2e78d37
 * Purpose, provenance and license terms: see modules/3.3.0/tom-jei-b2e78d37/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
