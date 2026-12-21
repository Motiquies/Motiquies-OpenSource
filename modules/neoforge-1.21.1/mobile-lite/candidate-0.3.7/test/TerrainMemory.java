package org.motiquies.mobilelite;
public final class TerrainMemory {
    private TerrainMemory(){}
    private static final ThreadLocal<Boolean> sparse=new ThreadLocal<>();
    public static boolean enter(int sections){
        boolean wasSparse=Boolean.TRUE.equals(sparse.get());
        if(sections>0 && sections<=64)sparse.set(Boolean.TRUE);else sparse.remove();
        return wasSparse;
    }
    public static void leave(boolean wasSparse){
        if(wasSparse)sparse.set(Boolean.TRUE);else sparse.remove();
    }
    public static boolean sparseRegion(){return Boolean.TRUE.equals(sparse.get());}
    public static int capacity(int initial,boolean lowRemoteSession){
        return lowRemoteSession&&initial==193536?96768:initial;
    }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/mobile-lite/candidate-0.3.7/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
