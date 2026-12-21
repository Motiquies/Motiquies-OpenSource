package moe.motiquies.steady;

/** Per-body observation, sampled after each 40 Hz step. */
public final class Rebound {
    private int climb, delay;
    private static final int WAIT_STEPS=68; // 1.7 s after third rebound, at 40 Hz
    public boolean idle(){return count==0 && budget==0 && climb==0 && previousY>=-0.45;}
    private int age, count, gap, budget;
    private double previousY, firstHeight;
    private Object identity;
    public void reset() {
        identity=null;
        age=count=gap=budget=climb=delay=0;
        previousY=0;
    }
    public boolean update(Object body,double height,double vy,double horizontalSquared,double angularSquared) {
        if(body!=identity) { reset(); identity=body; }
        if(vy>5.5 && Double.isFinite(vy)){
            reset();identity=body;climb=120;return false;
        }
        if(climb>0){--climb;return false;}
        if(!Double.isFinite(height) || !(Math.abs(vy)<24) ||
           !(horizontalSquared<=6.25) || !(angularSquared<=1.44)) {
            reset();
            return false;
        }
        double last=previousY;
        previousY=vy;
        if(budget>0) {
            if(vy>3 || vy< -4 || Math.abs(height-firstHeight)>1.25) {reset();return false;}
            if(delay>0){--delay;return false;}
            --budget;
            return true;
        }
        if(count>0 && (++age>104 || Math.abs(height-firstHeight)>1.25 || vy>5.5)) {
            count=age=gap=0;
        }
        if(gap>0) --gap;
        if(last>=-0.45 || vy<=0.15 || vy-last<1.0 || gap>0)return false;
        if(count==0) {
            if(last> -3 || vy>5.5)return false;
            firstHeight=height;
            age=0;
        }
        gap=5;
        if(++count<3)return false;
        count=gap=age=0;
        if(vy>3)return false;
        budget=48;
        delay=WAIT_STEPS-1;
        return false;
    }
}
