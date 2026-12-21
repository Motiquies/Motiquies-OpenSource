package org.motiquies.tomjei;

import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** Compare actual compiled runtime methods with the frozen, reviewed 1.0.2 artifact. */
public final class ProductionBehaviorParityTest {
    public static void main(String[] args) throws Exception {
        try (var legacy = new JarFile(args[0]); var product = new JarFile(args[1])) {
            int preserved = 0, removed = 0;
            for (var entry : Collections.list(product.entries())) {
                if (!entry.getName().endsWith(".class")) continue;
                var oldEntry = Objects.requireNonNull(legacy.getJarEntry(entry.getName()), "Unexpected new runtime class");
                var before = MixinBytecodeContractTest.node(legacy.getInputStream(oldEntry).readAllBytes());
                var after = MixinBytecodeContractTest.node(product.getInputStream(entry).readAllBytes());
                var expectedRemoved = entry.getName().endsWith("/TomJeiIsolationMod.class") ? Set.of("probeSnapshot")
                    : entry.getName().endsWith("/TomTerminalSearchMixin.class")
                    ? Set.of("motiquies$searchText", "motiquies$searchFocused", "motiquies$searchMode") : Set.<String>of();
                for (var method : before.methods) {
                    var replacement = after.methods.stream().filter(m -> m.name.equals(method.name) && m.desc.equals(method.desc)).findFirst();
                    if (expectedRemoved.contains(method.name)) {
                        MixinBytecodeContractTest.require(replacement.isEmpty(), "Shipped diagnostic method: " + method.name); removed++;
                    } else {
                        MixinBytecodeContractTest.require(replacement.isPresent(), "Lost runtime method: " + method.name);
                        MixinBytecodeContractTest.require(MixinBytecodeContractTest.code(method).equals(MixinBytecodeContractTest.code(replacement.orElseThrow())), "Changed runtime instructions: " + entry.getName() + ":" + method.name); preserved++;
                    }
                }
                MixinBytecodeContractTest.require(after.methods.size() == before.methods.size() - expectedRemoved.size(), "Unexpected product method");
                var oldInterfaces = new ArrayList<>(before.interfaces); oldInterfaces.remove("org/motiquies/tomjei/TomSearchProbeView");
                MixinBytecodeContractTest.require(oldInterfaces.equals(after.interfaces), "Changed legitimate interface");
                var oldFields = before.fields.stream().filter(f -> !(entry.getName().endsWith("/TomTerminalSearchMixin.class") && f.name.equals("buttonSearchType"))).map(f -> f.name+f.desc+f.access).toList();
                MixinBytecodeContractTest.require(oldFields.equals(after.fields.stream().map(f -> f.name+f.desc+f.access).toList()), "Changed legitimate fields");
            }
            MixinBytecodeContractTest.require(removed == 4, "Diagnostic removals not exercised");
            System.out.println("PRODUCTION BEHAVIOR PARITY PASS: " + preserved + " runtime method bodies identical; four diagnostic methods removed");
        }
    }
}
