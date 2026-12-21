import com.sun.jdi.*;
import com.sun.jdi.event.BreakpointEvent;
import com.sun.jdi.request.EventRequest;
import java.util.*;

/** Read-only, localhost-only probe for an already-running QA client. Never launches Minecraft. */
public final class RuntimeTomJeiProbe {
    public static void main(String[] args) throws Exception {
        if (args.length < 1 || args.length > 2 || (args.length == 2 && !args[1].equals("geometry")))
            throw new IllegalArgumentException("Usage: RuntimeTomJeiProbe <QA-JDWP-port> [geometry]");
        int port = Integer.parseInt(args[0]);
        if (port < 49152 || port > 65535) throw new IllegalArgumentException("QA debug port required");
        var connector = Bootstrap.virtualMachineManager().attachingConnectors().stream()
                .filter(c -> c.name().equals("com.sun.jdi.SocketAttach")).findFirst().orElseThrow();
        var parameters = connector.defaultArguments();
        parameters.get("hostname").setValue("127.0.0.1");
        parameters.get("port").setValue(Integer.toString(port));
        parameters.get("timeout").setValue("5000");
        var vm = connector.attach(parameters);
        try {
            var minecraft = vm.classesByName("net.minecraft.client.Minecraft").stream().findFirst().orElseThrow();
            var tick = minecraft.methodsByName("tick", "()V").stream().findFirst().orElseThrow();
            var breakpoint = vm.eventRequestManager().createBreakpointRequest(tick.location());
            breakpoint.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD);
            breakpoint.enable();
            long deadline = System.nanoTime() + 8_000_000_000L;
            while (System.nanoTime() < deadline) {
                var events = vm.eventQueue().remove(1000);
                if (events == null) continue;
                try {
                    for (var event : events) {
                        if (!(event instanceof BreakpointEvent ready) || !ready.request().equals(breakpoint)) continue;
                        breakpoint.disable();
                        if (args.length == 2) {
                            System.out.println(json(geometry(vm, minecraft)));
                            return;
                        }
                        var mod = (ClassType)vm.classesByName("org.motiquies.tomjei.TomJeiIsolationMod")
                                .stream().findFirst().orElseThrow(() -> new IllegalStateException("Compatibility mod not loaded"));
                        var method = mod.methodsByName("probeSnapshot", "()Ljava/lang/String;").getFirst();
                        var result = (StringReference)mod.invokeMethod(ready.thread(), method, List.of(), ObjectReference.INVOKE_SINGLE_THREADED);
                        System.out.println(result.value());
                        return;
                    }
                } finally { events.resume(); }
            }
            throw new IllegalStateException("Timed out waiting for client tick");
        } finally { vm.dispose(); }
    }

    private static Value field(ObjectReference object, String name) {
        if (object == null) return null;
        Field field = object.referenceType().fieldByName(name);
        return field == null ? null : object.getValue(field);
    }
    private static ObjectReference object(ObjectReference object, String name) {
        return (ObjectReference)field(object, name);
    }
    private static Object scalar(Value value) {
        if (value instanceof IntegerValue x) return x.value();
        if (value instanceof DoubleValue x) return x.value();
        if (value instanceof BooleanValue x) return x.value();
        if (value instanceof StringReference x) return x.value();
        if (value instanceof LongValue x) return x.value();
        return value == null ? null : value.toString();
    }
    private static Map<String, Object> readFields(ObjectReference object, String... names) {
        var result = new LinkedHashMap<String, Object>();
        if (object == null) return result;
        result.put("class", object.referenceType().name());
        for (String name : names) result.put(name, scalar(field(object, name)));
        return result;
    }
    private static double number(ObjectReference object, String name) {
        Object value = scalar(field(object, name));
        if (!(value instanceof Number number)) throw new IllegalStateException("Missing numeric geometry field " + name);
        return number.doubleValue();
    }
    private static List<Double> scaledRect(double x, double y, double width, double height, double sx, double sy) {
        return List.of(x * sx, y * sy, width * sx, height * sy);
    }
    private static Map<String, Object> rect(ObjectReference box, double screenX, double screenY, double frameX, double frameY) {
        var data = readFields(box, "x", "y", "width", "height", "focused", "visible", "active", "value");
        if (box == null) return data;
        double x = number(box, "x"), y = number(box, "y"), width = number(box, "width"), height = number(box, "height");
        data.put("guiRectXYWH", List.of(x, y, width, height));
        data.put("windowScreenRectXYWH", scaledRect(x, y, width, height, screenX, screenY));
        data.put("framebufferRectXYWH", scaledRect(x, y, width, height, frameX, frameY));
        data.put("guiCenter", List.of(x + width / 2, y + height / 2));
        data.put("windowScreenCenter", List.of((x + width / 2) * screenX, (y + height / 2) * screenY));
        data.put("framebufferCenter", List.of((x + width / 2) * frameX, (y + height / 2) * frameY));
        return data;
    }
    private static Map<String, Object> geometry(VirtualMachine vm, ReferenceType minecraftType) {
        var minecraft = (ObjectReference)minecraftType.getValue(minecraftType.fieldByName("instance"));
        var window = object(minecraft, "window");
        var screen = object(minecraft, "screen");
        var result = new LinkedHashMap<String, Object>();
        result.put("readonly", true);
        result.put("noTargetMethodsInvoked", true);
        result.put("screen", readFields(screen, "width", "height", "leftPos", "topPos"));
        result.put("window", readFields(window, "width", "height", "framebufferWidth", "framebufferHeight", "guiScaledWidth", "guiScaledHeight", "guiScale", "x", "y"));
        double sx = number(window, "width") / number(window, "guiScaledWidth");
        double sy = number(window, "height") / number(window, "guiScaledHeight");
        double fx = number(window, "framebufferWidth") / number(window, "guiScaledWidth");
        double fy = number(window, "framebufferHeight") / number(window, "guiScaledHeight");
        result.put("guiToWindowScreenXY", List.of(sx, sy));
        result.put("guiToFramebufferXY", List.of(fx, fy));
        result.put("tomSearch", rect(object(screen, "searchField"), sx, sy, fx, fy));
        var button = object(screen, "buttonSearchType");
        result.put("tomSearchModeButton", rect(button, sx, sy, fx, fy));
        result.put("tomButtonSearchType", scalar(field(button, "searchType")));
        var menu = object(screen, "menu");
        result.put("tomMenu", readFields(menu, "searchType", "search", "sorting", "modes"));
        var popup = object(screen, "popup");
        var popupData = readFields(popup, "x", "y", "selected");
        popupData.put("open", object(popup, "menu") != null);
        if (popup != null) {
            double px = number(popup, "x"), py = number(popup, "y");
            var rows = new ArrayList<Object>();
            for (int i = 0; i < 4; i++) {
                var row = new LinkedHashMap<String, Object>();
                row.put("bit", 1 << i);
                row.put("guiHitRectXYWH", List.of(px, py + 10 * i, 100, 8));
                row.put("guiClick", List.of(px + 50, py + 10 * i + 4));
                row.put("windowScreenClick", List.of((px + 50) * sx, (py + 10 * i + 4) * sy));
                row.put("framebufferClick", List.of((px + 50) * fx, (py + 10 * i + 4) * fy));
                rows.add(row);
            }
            popupData.put("rowsWhenOpen", rows);
        }
        result.put("tomSearchModePopup", popupData);
        var handler = vm.classesByName("com.tom.storagemod.jei.JEIHandler").stream().findFirst().orElse(null);
        var runtime = handler == null ? null : (ObjectReference)handler.getValue(handler.fieldByName("jeiRuntime"));
        var overlay = object(runtime, "ingredientListOverlay");
        var jeiSearch = object(overlay, "searchField");
        var jei = rect(jeiSearch, sx, sy, fx, fy);
        jei.put("actualClickableArea", rect(object(jeiSearch, "area"), sx, sy, fx, fy));
        jei.put("backgroundBounds", rect(object(jeiSearch, "backgroundBounds"), sx, sy, fx, fy));
        result.put("jeiSearch", jei);
        result.put("coordinateNotes", "Rects are x,y,width,height. Window-screen pixels match GLFW cursor input; framebuffer pixels match screenshots. Use fresh GUI centers for Screen.mouseClicked input; use windowScreenCenter for actual GLFW/raw cursor input. Window x/y is screen origin; client-area coordinates above exclude decorations.");
        return result;
    }
    private static String json(Object value) {
        if (value == null) return "null";
        if (value instanceof String text) return '"' + text.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n").replace("\r", "\\r") + '"';
        if (value instanceof Map<?, ?> map) {
            var parts = new ArrayList<String>();
            for (var entry : map.entrySet()) parts.add(json(String.valueOf(entry.getKey())) + ":" + json(entry.getValue()));
            return "{" + String.join(",", parts) + "}";
        }
        if (value instanceof Iterable<?> values) {
            var parts = new ArrayList<String>(); for (var item : values) parts.add(json(item));
            return "[" + String.join(",", parts) + "]";
        }
        return String.valueOf(value);
    }
}
