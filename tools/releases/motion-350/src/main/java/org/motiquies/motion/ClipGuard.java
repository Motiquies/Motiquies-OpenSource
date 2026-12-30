package org.motiquies.motion;

import org.joml.Matrix4f;
import org.joml.Matrix4fc;

/** Fail open when the active render pass is not a normal camera-relative draw. */
public final class ClipGuard {
    private static final double EXTENT = 8;
    private static final ThreadLocal<ClipGuard> PER_THREAD =
            ThreadLocal.withInitial(ClipGuard::new);
    private final Matrix4f transform = new Matrix4f();

    public static ClipGuard current() { return PER_THREAD.get(); }

    private static boolean close(double a, double b, double tolerance) {
        return Math.abs(a-b) < tolerance;
    }

    private static boolean beyond(double x, double y, double z, double t) {
        // Require all eight corners of a generous 16x16x16 box beyond a side plane.
        // Never reject solely by near or far clip distance.
        return t + EXTENT * (Math.abs(x) + Math.abs(y) + Math.abs(z)) < -.5;
    }

    public boolean outside(Matrix4fc projection, Matrix4fc view, Matrix4fc pose,
                           double dx, double dy, double dz, double fx, double fy, double fz) {
        double distance = dx*dx+dy*dy+dz*dz;
        if (!(distance > 16*16 && distance < 160*160)
                || !close(projection.m23(), -1, .001)
                || !close(projection.m33(), 0, .001)
                || !projection.isFinite() || !view.isFinite() || !pose.isFinite()) return false;
        var m = transform.set(view).mul(pose);
        // Reject relative transforms, sublevels, portals and camera offsets.
        if (!close(m.m02(), -fx, .03) || !close(m.m12(), -fy, .03)
                || !close(m.m22(), -fz, .03)
                || !close(m.m32(), -(dx*fx+dy*fy+dz*fz), 1.75)
                || !close(m.m30()*m.m30()+m.m31()*m.m31()+m.m32()*m.m32(),
                          distance, 2.2*Math.sqrt(distance))) return false;
        m.mulLocal(projection);
        if (!m.isFinite()) return false;
        return beyond(m.m03()+m.m00(),m.m13()+m.m10(),m.m23()+m.m20(),m.m33()+m.m30())
            || beyond(m.m03()-m.m00(),m.m13()-m.m10(),m.m23()-m.m20(),m.m33()-m.m30())
            || beyond(m.m03()+m.m01(),m.m13()+m.m11(),m.m23()+m.m21(),m.m33()+m.m31())
            || beyond(m.m03()-m.m01(),m.m13()-m.m11(),m.m23()-m.m21(),m.m33()-m.m31());
    }
}
