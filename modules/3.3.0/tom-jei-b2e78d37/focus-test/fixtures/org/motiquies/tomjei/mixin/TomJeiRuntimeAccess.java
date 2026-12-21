package org.motiquies.tomjei.mixin;
import mezz.jei.api.runtime.IJeiRuntime;
/** Headless call boundary delegates to the actual woven plugin accessor, not a manual runtime slot. */
public interface TomJeiRuntimeAccess {
    static IJeiRuntime motiquies$getRuntime(){return org.motiquies.tomjei.FocusEventContractTest.currentRuntime();}
}
