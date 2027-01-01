"""Follow a real operation using one camera. Raw cursor and pixels are never re-created."""
from route_motion import *
from shore import Rush, native
from pathlib import Path
from bisect import bisect_right
import cv2,numpy as np
from functools import lru_cache

class Rolls:
    def __init__(self):
        self.streams={}
    def read(self,name,t):
        name=str(name)
        if name not in self.streams:
            if len(self.streams)>=3:
                self.streams.pop(next(iter(self.streams))).close()
            self.streams[name]=Rush(Path('../../take-reel')/(name+'.mp4') if not Path(name).is_absolute() else Path(name))
        f=self.streams[name]
        return f(round(t*f.fps))
    def close(self):
        for f in self.streams.values():f.close()
        self.streams.clear()
def cut(img,x,y,w,h,ow=552):
    oh=round(ow*h/w);b,s,c=surface(ow,oh);pic(c,img,0,0,ow,oh,src=(x,y,w,h));return native(b)
def arrival(knots,t,softly=True):
    if t<=knots[0][0]:return knots[0][1:]
    for i,(t1,*b) in enumerate(knots[1:]):
        if t<=t1:
            t0,*a=knots[i]
            p=ss(t,t0,t1-t0) if softly else sat((t-t0)/(t1-t0))
            return tuple(mix(j,k,p) for j,k in zip(a,b))
    return tuple(knots[-1][1:])
def lens(c,img,center,dest,area=None):
    if area is None:area=0,0,img.width(),img.height()
    sx,sy,sw,sh=area
    x,y,w,h=dest
    cx,cy,ww=center
    ww=min(sw,sh*w/h,ww)
    hh=ww*h/w
    bx=max(sx,min(cx-ww/2,sx+sw-ww))
    by=max(sy,min(cy-hh/2,sy+sh-hh))
    pic(c,img,x,y,w,h,src=(bx,by,ww,hh))
    def mapping(x0,y0,*args):return (x+(x0-bx)*w/ww,y+(y0-by)*h/hh,*[a*w/ww for a in args])
    return mapping
def trace(c,pt,t,start,end,tone=SEA):
    a=soft(t,start,.42)*(1-ss(t,end-.32,.33))
    if a<.001:return
    x,y,w,h=pt
    l=x-12;r=x+w+12;u=y-8;b=y+h+8
    phase=ss(t,start,.52);swell=5*(1-phase)
    for off,col,lw in ((1,white,11),(0,tone,6)):
        for xx,yy,v,k in [(l,u,1,1),(r,b,-1,-1),(l,b,1,-1),(r,u,-1,1)]:
            j=xx-v*swell;f=yy-k*swell+off;ln=min(34,w*.24);hj=min(h*.42,29.)
            path=sk.Path().moveTo(j+v*ln,f).lineTo(j+v*8,f).quadTo(j,f,j,f+k*8).lineTo(j,f+k*hj)
            stroke(c,path,alpha(col,a),lw,soft(t,start,.36))
    if w>100:
        line(c,(l+38,b),(r-38,b),alpha(tone,a*.9),4.4,ss(t,start+.1,.55))
def band(c,label,first,second,frac,t,ttl=1,accent=AQUA):
    # The readable caption is physically outside the source picture.
    box(c,0,913,W,167,0,DEEP)
    line(c,(0,914),(W,914),0xff376875,4)
    line(c,(0,914),(W,914),accent,5,sat(frac))
    k=soft(t,0,.32)
    tx(c,label,72,975,33,accent,'Medium','l',550)
    tx(c,second,1852,975,32,0xffc0dbe1,'Regular','r',1210)
    tx(c,first,70,1048+6*(1-k),47,white,'Medium','l',1780,ttl*(.52+.48*k))
def no_cursor_frame(w,h,img,center):
    b,s,c=surface(w,h);lens(c,img,center,(0,0,w,h));return native(b)
def findcue(data,t):
    return data[max(0,bisect_right([e[0] for e in data],t)-1)]
def dim(c,area,a=1):
    c.drawRect(R(*area),paint(alpha(DEEP,a)))
def chapter(t):
    return '%02d:%02d'%(int(t//60),int(t)%60)
