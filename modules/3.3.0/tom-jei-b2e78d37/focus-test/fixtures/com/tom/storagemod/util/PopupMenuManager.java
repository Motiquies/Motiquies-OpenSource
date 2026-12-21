package com.tom.storagemod.util;
public class PopupMenuManager {
    public boolean consume;
    public int calls;
    public boolean keyPressed(int key,int scan,int mods){calls++;return consume;}
}

/*
 * Motiquies Open Source component source: modules/3.3.0/tom-jei-b2e78d37
 * Purpose, provenance and license terms: see modules/3.3.0/tom-jei-b2e78d37/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
