package org.motiquies.client;

/** One source commit and its in-memory handoff, all inside the native processor boundary. */
final class NativeMapCommit {
    record Outcome<R>(boolean deferred, R receipt) {}
    interface Access<R> {
        void pauseRender(); void resumeRender(); NativeMapReloadQueue.Region existingRegion();
        R commitSource(); boolean affectsRegion(R receipt); boolean currentView(); void retainDirtyRegion();
    }
    static <R> Outcome<R> attempt(Access<R> access) {
        access.pauseRender();
        try {
            var region = access.existingRegion();
            if (region == null) return new Outcome<>(false, access.commitSource());
            region.pauseWriter();
            try {
                synchronized (region.lock()) {
                    if (!region.canReload()) return new Outcome<>(true, null);
                    R receipt = access.commitSource();
                    if (receipt == null || !access.affectsRegion(receipt)) return new Outcome<>(false, receipt);
                    if (!region.invalidateCache()) return new Outcome<>(true, null);
                    if (region.loadState() == 2) region.clearLoadedData();
                    region.markTerrain();
                    // requestLoad prepares highlights and is main-thread-only. State4 already
                    // contains no old terrain, so native saves cannot undo this source commit.
                    access.retainDirtyRegion();
                    return new Outcome<>(false, receipt);
                }
            } finally {
                region.resumeWriter();
            }
        } finally {
            access.resumeRender();
        }
    }
}
