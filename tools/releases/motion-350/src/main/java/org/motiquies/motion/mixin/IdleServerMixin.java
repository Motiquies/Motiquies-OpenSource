package org.motiquies.motion.mixin;

import dev.latvian.apps.tinyserver.HTTPServer;
import java.util.concurrent.locks.LockSupport;
import org.motiquies.motion.Options;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

/** Only park the local server's own empty selector loop, never a caller of isRunning. */
@Mixin(targets = "dev.latvian.mods.kubejs.web.KJSHTTPServer", remap = false)
abstract class IdleServerMixin extends HTTPServer<dev.latvian.apps.tinyserver.http.HTTPRequest> {
    @Unique private volatile Thread motiquies$listener;
    @Unique private int motiquies$empty;

    protected IdleServerMixin() { super(null); }

    @Override
    protected void serverStarted() {
        super.serverStarted();
        motiquies$listener = Thread.currentThread();
    }

    @Override
    public boolean isRunning() {
        if (!super.isRunning()) return false;
        if (Thread.currentThread() == motiquies$listener && Options.idle
                && connections().isEmpty() && (++motiquies$empty & 3) == 0) {
            LockSupport.parkNanos(1_000_000L);
            return super.isRunning();
        }
        return true;
    }

    @Override
    protected void serverStopped(Throwable error) {
        motiquies$listener = null;
        super.serverStopped(error);
    }
}
