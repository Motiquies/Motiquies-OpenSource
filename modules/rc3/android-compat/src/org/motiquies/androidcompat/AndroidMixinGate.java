package org.motiquies.androidcompat;

import java.util.List;
import java.util.Locale;
import java.util.Set;
import org.lwjgl.opengl.GL11C;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

public final class AndroidMixinGate implements IMixinConfigPlugin {
    private static Boolean kryptonWrapper;
    private boolean android;

    static boolean isAndroid(String osVersion, String pojav, String javaHome) {
        return osVersion.startsWith("Android-") || pojav != null && javaHome.startsWith("/data/");
    }

    public static boolean isKryptonWrapper(String glString) {
        return glString != null && glString.toLowerCase(Locale.ROOT).contains("krypton wrapper");
    }

    public static boolean usesKryptonWrapper() {
        // Only called on the render thread with a current GL context.
        if (kryptonWrapper == null) {
            kryptonWrapper = isKryptonWrapper(GL11C.glGetString(GL11C.GL_VERSION))
                    || isKryptonWrapper(GL11C.glGetString(GL11C.GL_RENDERER));
        }
        return kryptonWrapper;
    }

    @Override
    public void onLoad(String mixinPackage) {
        android = isAndroid(System.getProperty("os.version", ""), System.getenv("POJAV_LAUNCHER"),
                System.getProperty("java.home", ""));
    }

    @Override public String getRefMapperConfig() { return null; }
    @Override public boolean shouldApplyMixin(String targetClassName, String mixinClassName) { return android; }
    @Override public void acceptTargets(Set<String> myTargets, Set<String> otherTargets) { }
    @Override public List<String> getMixins() { return List.of(); }
    @Override public void preApply(String name, ClassNode node, String mixin, IMixinInfo info) { }
    @Override public void postApply(String name, ClassNode node, String mixin, IMixinInfo info) { }
}
