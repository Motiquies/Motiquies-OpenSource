package org.motiquies.retry;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;

/** Loads only the shipped add-on's pause/retry state machine in a disposable test instance. */
public final class RetryProbe {
    public static void main(String[] args) throws Exception {
        Path root = Path.of(".").toRealPath();
        if (!"mqs-offline-352".equals(Files.readString(root.resolve("qa-only"))))
            throw new IllegalArgumentException("Not QA");
        var gate = new RetryGate(root, Instant.now());
        var status = gate.observe(null);
        if (args[0].equals("normal")) {
            if (status != null) throw new AssertionError("retry shown on healthy instance");
            System.out.println("retry hidden");
            return;
        }
        if (status == null || !status.canRetry() || !status.fault().rollback() ||
                !status.fault().source().equals("3.5.1") || !status.fault().target().equals("3.5.2"))
            throw new AssertionError("retry unavailable after rollback: " + status);
        if (args[0].equals("retry")) gate.retry(status);
        System.out.println("rollback visible");
    }
}
