package org.motiquies.tomjei;

import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.util.*;
import org.spongepowered.asm.launch.MixinBootstrap;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.service.MixinService;

public final class MixinBytecodeContractTest {
    static String code(MethodNode method) {
        method.maxStack = 0;
        method.maxLocals = 0;
        var text = new Textifier();
        method.accept(new TraceMethodVisitor(text));
        return text.getText().toString();
    }
    static ClassNode node(byte[] bytes) {
        var node = new ClassNode(); new ClassReader(bytes).accept(node, ClassReader.SKIP_DEBUG | ClassReader.SKIP_FRAMES); return node;
    }
    static void require(boolean condition, String message) { if (!condition) throw new AssertionError(message); }
    public static void main(String[] args) throws Exception {
        MixinBootstrap.init();
        MixinEnvironment.getCurrentEnvironment().setSide(MixinEnvironment.Side.CLIENT);
        Mixins.addConfiguration("motiquies_tom_jei_isolation.mixins.json");
        var service = (OfflineMixinService)MixinService.getService();
        var transformer = service.transformer();
        var output = Path.of(args[0]); Files.createDirectories(output);
        var audit = new ArrayList<String>();
        audit.add("class\tmethod\tclassification");
        int unchanged = 0;
        for (String name : List.of("com.tom.storagemod.jei.JEIHandler", "com.tom.storagemod.jei.JEIHandler$3",
                "com.tom.storagemod.screen.AbstractStorageTerminalScreen")) {
            byte[] original = service.read(name);
            byte[] transformed = transformer.transformClassBytes(name, name, original);
            require(!Arrays.equals(original, transformed), "Mixin did not transform " + name);
            var before = node(original); var after = node(transformed);
            new ClassReader(transformed).accept(new CheckClassAdapter(new ClassWriter(0), false), 0);
            Set<String> changed = new TreeSet<>();
            for (var method : before.methods) {
                var replacement = after.methods.stream().filter(m -> m.name.equals(method.name) && m.desc.equals(method.desc)).findFirst().orElseThrow();
                boolean altered = !code(method).equals(code(replacement));
                audit.add(name + "\t" + method.name + method.desc + "\t" + (altered ? "changed" : "unchanged"));
                if (altered) changed.add(method.name + method.desc); else unchanged++;
            }
            Set<String> allowed = name.endsWith("$3") ? Set.of("setSearch(Ljava/lang/String;)V")
                    : name.endsWith("AbstractStorageTerminalScreen") ? Set.of("onPacket()V", "keyPressed(III)Z") : Set.of();
            require(changed.equals(allowed), "Unexpected changed original methods in " + name + ": " + changed);
            require(before.fields.size() == after.fields.size(), "Original Tom fields changed");
            for (var field : before.fields) {
                require(after.fields.stream().anyMatch(f -> f.name.equals(field.name) && f.desc.equals(field.desc)
                        && f.access == field.access && Objects.equals(f.value, field.value)), "Original field changed: " + field.name);
            }
            for (var method : after.methods) {
                if (before.methods.stream().noneMatch(m -> m.name.equals(method.name) && m.desc.equals(method.desc))) {
                    require(method.name.startsWith("motiquies$getRuntime") || method.name.endsWith("motiquies$independentSearch")
                            || method.name.endsWith("motiquies$respectJeiFocus")
                            || method.name.endsWith("motiquies$yieldJeiFocus")
                            || (name.equals("com.tom.storagemod.jei.JEIHandler") && method.name.equals("onRuntimeUnavailable") && method.desc.equals("()V")),
                            "Unexpected added method: " + method.name);
                    audit.add(name + "\t" + method.name + method.desc + "\tadded");
                }
            }
            var path = output.resolve(name.replace('.', '/') + ".class"); Files.createDirectories(path.getParent()); Files.write(path, transformed);
            System.out.println("TRANSFORMED " + name + " changedOriginalMethods=" + changed);
        }
        require(Mixins.getConfigs().isEmpty(), "Some configured mixins were not processed");
        Files.write(output.getParent().resolve("method-diff.tsv"), audit);
        System.out.println("MIXIN BYTECODE PASS: " + unchanged + " original methods unchanged; only setSearch, onPacket and keyPressed changed");
    }
}

/*
 * Motiquies Open Source component source: modules/3.3.0/tom-jei-b2e78d37
 * Purpose, provenance and license terms: see modules/3.3.0/tom-jei-b2e78d37/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
