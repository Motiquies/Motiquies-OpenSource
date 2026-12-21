package com.tom.storagemod.util;
public class PopupMenuManager {
    public boolean consume;
    public int calls;
    public boolean keyPressed(int key,int scan,int mods){calls++;return consume;}
}
