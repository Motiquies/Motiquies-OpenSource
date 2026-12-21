package org.motiquies.tomjei;

import com.tom.storagemod.jei.JEIHandler;
import java.lang.reflect.Method;
import java.nio.file.*;
import mezz.jei.api.runtime.*;
import net.minecraft.client.gui.components.EditBox;

/** Tests real cancellation/guard logic against headless boundaries, not Minecraft UI behavior. */
public final class SearchIsolationContractTest {
    static int failures;
    static int checks;
    static boolean candidate;
    static Class<?> bridgeClass;
    static class Runtime implements IJeiRuntime, IIngredientFilter, IIngredientListOverlay {
        String text = "jei-history-sentinel";
        boolean focused;
        int writes;
        public IIngredientFilter getIngredientFilter() { return this; }
        public IIngredientListOverlay getIngredientListOverlay() { return this; }
        public void setFilterText(String value) { text = value; writes++; }
        public String getFilterText() { return text; }
        public boolean hasKeyboardFocus() { return focused; }
    }
    static void check(boolean condition, String label) {
        checks++;
        if (!condition) { failures++; System.err.println("FAIL " + label); }
    }
    static void invokeBridge(String query) throws Exception {
        var constructor = bridgeClass.getDeclaredConstructor();
        constructor.setAccessible(true);
        Object instance = constructor.newInstance();
        var method = bridgeClass.getDeclaredMethod("setSearch", String.class);
        method.setAccessible(true);
        method.invoke(instance, query);
    }
    static void packetFocus(EditBox box, boolean value, IJeiRuntime runtime) throws Exception {
        if (candidate) {
            Class.forName("org.motiquies.tomjei.TomSearchFocusGuard")
                .getMethod("apply", EditBox.class, boolean.class, IJeiRuntime.class)
                .invoke(null, box, value, runtime);
        } else {
            // Exactly the original onPacket EditBox.setFocused(true) boundary.
            box.setFocused(value);
        }
    }
    public static void main(String[] args) throws Exception {
        candidate = args[0].equals("candidate");
        String bridgeName = "com.tom.storagemod.jei.JEIHandler$3";
        if (candidate) {
            byte[] transformed = Files.readAllBytes(Path.of(System.getProperty("tom.transformed.dir"), bridgeName.replace('.', '/') + ".class"));
            class ByteArrayLoader extends ClassLoader {
                ByteArrayLoader() { super(SearchIsolationContractTest.class.getClassLoader()); }
                Class<?> define() { return defineClass(bridgeName, transformed, 0, transformed.length); }
            }
            bridgeClass = new ByteArrayLoader().define();
        } else bridgeClass = Class.forName(bridgeName);
        var runtime = new Runtime();
        JEIHandler.jeiRuntime = runtime;
        // Inputs represent resulting Tom queries. Real keyboard/IME/paste dispatch is a game QA gate.
        int queryCase = 0;
        for (String query : new String[]{"a", "ab", "a", "", "粘贴 iron", "@minecraft", "saved-terminal-history"}) {
            invokeBridge(query);
            check(runtime.text.equals("jei-history-sentinel"), "Tom bridge must preserve JEI query, case " + queryCase++);
        }
        check(runtime.writes == 0, "Tom bridge must not create JEI filter writes/history side effects");
        var box = new EditBox();
        runtime.focused = true;
        packetFocus(box, true, runtime);
        check(!box.isFocused(), "server onPacket auto-focus must yield to active JEI search");
        box.setFocused(true);
        packetFocus(box, true, runtime);
        check(!box.isFocused(), "a repeated packet must clear stale simultaneous Tom focus");
        runtime.focused = false;
        packetFocus(box, true, runtime);
        check(box.isFocused(), "existing Tom auto-focus preference remains when JEI is not focused");
        packetFocus(box, false, runtime);
        check(!box.isFocused(), "explicit blur remains effective");
        packetFocus(box, true, null);
        check(box.isFocused(), "JEI runtime absent preserves Tom auto-focus");
        runtime.focused = true;
        JEIHandler.jeiRuntime = null;
        invokeBridge("reconnect");
        check(runtime.text.equals("jei-history-sentinel"), "unavailable runtime cannot mutate previous filter");
        JEIHandler.jeiRuntime = runtime;
        invokeBridge("reopened-terminal");
        check(runtime.text.equals("jei-history-sentinel"), "reopen/reconnect bridge remains isolated");
        System.out.println((candidate ? "CANDIDATE" : "BASELINE") + ": " + checks + " checks, " + failures + " failures");
        if (failures != 0) System.exit(1);
    }
}
