package org.motiquies.client;

import java.util.concurrent.CompletableFuture;
import java.util.function.BooleanSupplier;
import java.util.function.Supplier;

/** A receipt is completed only after a real, still-authorized native-boundary commit. */
final class NativeMapWriteRequest<R> {
    private final CompletableFuture<R> future = new CompletableFuture<>();
    CompletableFuture<R> future() { return future; }
    void cancel() { future.complete(null); }
    boolean attempt(BooleanSupplier ready, BooleanSupplier permitted, Supplier<NativeMapCommit.Outcome<R>> operation) {
        if (future.isDone()) return true;
        if (!permitted.getAsBoolean()) { cancel(); return true; }
        if (!ready.getAsBoolean()) return false;
        return attempt(permitted, operation);
    }
    boolean attempt(BooleanSupplier permitted, Supplier<NativeMapCommit.Outcome<R>> operation) {
        if (future.isDone()) return true;
        if (!permitted.getAsBoolean()) { cancel(); return true; }
        try {
            var result = operation.get();
            if (result.deferred()) return false;
            future.complete(permitted.getAsBoolean() ? result.receipt() : null);
            return true;
        } catch (RuntimeException | Error failure) {
            future.completeExceptionally(failure);
            throw failure;
        }
    }
}
