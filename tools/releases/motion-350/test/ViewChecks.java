package org.motiquies.motion;

import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.joml.Vector4f;
import java.util.Random;

/** All rejections must have an independent homogeneous separating plane. */
public final class ViewChecks {
    private static void check(boolean value) {
        if (!value) throw new AssertionError();
    }

    public static void main(String[] args) {
        var clip = ClipGuard.current();
        var projection = new Matrix4f().perspective(1.2f,1.6f,.05f,1000f);
        var view = new Matrix4f();
        var pose = new Matrix4f();
        check(!clip.outside(projection,view,pose.translation(0,0,-55),0,0,-55,0,0,-1));
        check(!clip.outside(projection,view,pose.translation(5,0,8),5,0,8,0,0,-1));
        check(!clip.outside(projection,view,pose.translation(0,0,60),0,0,60,0,0,1));
        check(!clip.outside(projection,view,pose.translation(90,0,0),2,0,0,0,0,-1));
        check(!clip.outside(projection,view,pose.translation(Float.NaN,0,15),100,0,15,0,0,-1));
        check(clip.outside(projection,view,pose.translation(0,0,60),0,0,60,0,0,-1));
        check(clip.outside(projection,view,pose.translation(-42,0,-9),-42,0,-9,0,0,-1));
        check(!clip.outside(new Matrix4f().ortho(-1,1,-1,1,0,1),view,pose, -42,0,-9,0,0,-1));
        int rejections = 0;
        var r = new Random(1776);
        for (int i=0;i<80000;i++) {
            float yaw = r.nextFloat()*6.28f;
            float pitch = r.nextFloat()*3.1f-1.55f;
            float x = r.nextFloat()*150-75;
            float y = r.nextFloat()*70-35;
            float z = r.nextFloat()*150-75;
            projection.identity().perspective(.35f+r.nextFloat()*1.9f, .45f+2.75f*r.nextFloat(), .05f, 500f);
            view.identity().rotateX(pitch).rotateY(yaw);
            var dir = view.positiveZ(new Vector3f()).negate();
            pose.translation(x,y,z);
            if (!clip.outside(projection,view,pose,x,y,z,dir.x,dir.y,dir.z)) continue;
            rejections++;
            int planes=15;
            for (int b=0;b<8;b++){
                Vector4f p = new Vector4f((b&1)==0?-8:8,(b&2)==0?-8:8,(b&4)==0?-8:8,1);
                p.mul(pose).mul(view).mul(projection);
                planes &= (p.x < -p.w?1:0) | (p.x > p.w?2:0) | (p.y < -p.w?4:0) | (p.y>p.w?8:0);
            }
            check(planes!=0);
        }
        check(rejections>10000);
        System.out.println("View checks passed, 80000 orientations, "+rejections+" conservative rejections");
    }
}
