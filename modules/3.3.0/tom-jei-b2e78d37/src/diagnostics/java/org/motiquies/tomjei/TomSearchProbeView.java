package org.motiquies.tomjei;

/** Read-only view used by a render-thread runtime probe. */
public interface TomSearchProbeView {
    String motiquies$searchText();
    boolean motiquies$searchFocused();
    int motiquies$searchMode();
}
