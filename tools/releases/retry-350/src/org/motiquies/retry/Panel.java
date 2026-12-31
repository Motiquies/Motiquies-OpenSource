package org.motiquies.retry;

/** Dimensions in GUI units. The smallest supported Minecraft screen is 320 by 240. */
record Panel(int x,int y,int width,int height,int pad,int control) {
    static Panel fit(int width,int height) {
        int w=Math.min(426,width-14), h=Math.min(244,height-38);
        return new Panel((width-w)/2,30+(height-h-30)/2,w,h,w>=360?11:7,height<230?17:20);
    }
    static int[] anchor(int width,int screenHeight,int w,boolean title) {
        // In 3.4.5 the second row starts at 91 even on a tall screen.
        // Anchor inside the gap below the 29..49 FOV row, regardless of GUI scale.
        if (!title) return new int[]{(width-w)/2, Math.max(52,Math.min(61,(screenHeight-240)/4+59))};
        int right=width-Math.max(19,width/12)-116;
        return new int[]{Math.max(65, Math.min((width-w)/2,right-w)),4};
    }
    int left(){return x+pad;}
    int right(){return x+width-pad;}
    int inner(){return width-2*pad;}
    int bottom(){return y+height;}
    int foot(){return bottom()-control-3;}
    int nav(){return y+(height<190?21:27);}
    int top(){return nav()+control+7;}
    int area(){return foot()-top()-9;}
    int text(int n){return top()+area()*(n*2+1)/12;}
}
