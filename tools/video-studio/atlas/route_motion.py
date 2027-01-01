"""Shared shot grammar for every guide. Positions refer to content, not a fixed slide grid."""
import math
from dataclasses import dataclass
from functools import lru_cache
import quiet
from pen import *

OCEAN=0xff123e4d
DEEP=0xff0d3340
SEA=0xff007f84
FLOW=0xff25c7bf
AQUA=0xff84eee1
CLOUD=0xffedf8f8
FOG=0xff92b9bb
BAY=0xff14699e
GOLD=0xffffcd76
ALERT=0xffaa492a

def ss(t,start=0.0,length=1.):
    k=sat((t-start)/max(.00001,length))
    return k*k*k*(k*(k*6-15)+10)
def soft(t,start=0.0,length=1.):
    k=sat((t-start)/max(.00001,length))
    return 1-(1-k)**3
def fwd(t,start=0.,length=1.):
    v=sat((t-start)/max(.00001,length))
    # Smooth acceleration and constant reading speed between the ends of a long map.
    k=.19
    return (v*v/(2*k) if v<k else (1-k)-(1-v)**2/(2*k) if v>1-k else v-k/2)/(1-k)
def rc(c,x,y,w,h,r=0):
    if r<.5:c.clipRect(R(x,y,w,h))
    else:c.clipRRect(sk.RRect.MakeRectXY(R(x,y,w,h),r,r),True)
def shadow(c,x,y,w,h,r=26,a=1):
    for blur,dy,op in [(17,10,.017),(11,7,.028),(6,5,.043),(2,2,.049)]:
        box(c,x-blur,y+dy-blur,w+2*blur,h+2*blur,r+blur,alpha(DEEP,op*a))

@lru_cache(1)
def paper():
    b,s,c=surface()
    c.drawRect(R(0,0,W,H),grad(0,0,W,H,0xfffafdff,0xffe8f7f9,0xffd8eff2))
    haze(c,1570,110,940,560,white,.92)
    haze(c,-110,800,1050,820,white,.96)
    return s.makeImageSnapshot()

def sea(c,t,dx=0,key='00'):
    pic(c,paper(),0,0,W,H)
    for i in range(8):
        m=24*i+17*math.sin(.27*t+i*.14)
        p=sk.Path().moveTo(-100,797+m)
        p.cubicTo(500-dx,660+m,1180-dx,1460-m,2050,610+m)
        stroke(c,p,alpha(SEA,.065 if i%4 else .135),1.8 if i%4 else 3.3)
    p=sk.Path().moveTo(-100,335)
    p.cubicTo(570-dx,415,1020-dx,10-28*math.sin(.33*t),2150,173)
    stroke(c,p,alpha(white,.68),5)
    from reel_room import backdrop
    backdrop(c,t,dx,key)

@dataclass(frozen=True)
class Stop:
    key:str
    col:int
    lane:float
    title:str
    short:str=''
    stamp:str=''
    branch:int=0 # 0 main • 1 second route • 2 exception
    def hue(self):
        return (SEA,BAY,ALERT)[self.branch]
def junction(c,x1,y1,x2,y2,q,color,opacity=1.):
    d=max(0,x2-x1)
    p=sk.Path().moveTo(x1,y1)
    p.cubicTo(x1+d*.62,y1,x2-d*.62,y2,x2,y2)
    from coast_blocks import track
    track(c,p,q,color,opacity,d)
def tiny_mark(c,t,x,y,w=220,opacity=1):
    # Only the project's approved existing 94-frame mark is used.
    mark(c,x,y,w,t,opacity,1.36)
def cover(c,image,x,y,w,h,r,op=1):
    if image is None or w<1:return
    a,b=image.width(),image.height()
    z=min(a/w,b/h)
    sub=((a-z*w)/2,(b-z*h)/2,z*w,z*h)
    c.save();rc(c,x,y,w,h,r)
    pic(c,image,x,y,w,h,op,sub);c.restore()

class Route:
    def __init__(self,key,title,stops,links,frames,tag='',advice=''):
        self.key=key;self.title=title;self.stops={s.key:s for s in stops}
        self.panels={}
        assert len(stops)==len(self.stops)>0
        self.links=links;self.frames=frames;self.tag=tag;self.advice=advice
        self.count=1+max(s.col for s in stops)
        self.lanes=max(1,2*max(abs(s.lane) for s in stops)+1)
        self.pitch=474.;self.dx=(self.count-1)*self.pitch
        self.full=min(1.,1720/(self.dx+358),665/(self.lanes*338))
        self.sz=min(1.1,680/(self.lanes*338))
        self.fitted=max(self.full,self.sz) if self.count>=5 else self.full
        self.offset=max(0,self.dx*.5-715/self.fitted)
        self.first=stops[0].key
        for a,b in links:
            assert self.stops[a].col<self.stops[b].col,(a,b)
        for s in stops:
            assert s.key in frames
    def center(self,s):return (s.col*self.pitch-self.dx*.5,s.lane*343.)
    def heading(self,c,t,v,active=None):
        a=soft(t,0,.68)*v
        if a<.001:return
        # Upper rail remains stationary so the viewer can follow the moving map.
        tiny_mark(c,t,83,47,230,a)
        tx(c,'入门指南    /    '+self.key,345,93,30,OCEAN,'Medium','l',385,a)
        tx(c,self.tag or '本集路线',1827,95,31,SEA,'Medium','r',810,a)
        tx(c,self.title,79,198+(1-a)*13,73,DEEP,'Bold','l',1745,a)
    def card(self,c,s,x,y,sz,op,selected=False,active=None,q=0.,image=None,goal=(0,0,1920,1080)):
        if op<.002:return
        co=s.hue()
        w=344*sz;h=193.5*sz
        x0=x-w/2;y0=y-(h+104*sz)/2
        if not selected and (x0>W+36 or y0>H+32 or x0+w<-32 or y0+h+104*sz<-40):return
        if q<.998:
            u=op*(1-ss(q,0,.79))
            if u>.003:
                shadow(c,x0-7*sz,y0-7*sz,w+14*sz,h+117*sz,23*sz,u)
                box(c,x0-7*sz,y0-7*sz,w+14*sz,h+117*sz,23*sz,alpha(white,u),alpha(co,u*(1 if selected else .33)),sz*(4 if selected else 1.8))
                tx(c,s.title,x0+11*sz,y0+h+44*sz,36*sz,DEEP,'Bold','l',w-22*sz,u)
                tx(c,s.short,x0+11*sz,y0+h+85*sz,25*sz,co,'Medium','l',w-22*sz,u)
        if q>0 and image is not None and s.key in self.panels:
            self.open_card(c,s,x0,y0,w,h,sz,q,image)
            return
        if q>0:
            gx,gy,gw,gh=goal
            x0,y0,w,h=(mix(j,k,q) for j,k in zip((x0,y0,w,h),goal))
        cover(c,image if image is not None else self.frames[s.key],x0,y0,w,h,17*sz*(1-q),op)
        if q<.94:
            u=(1-ss(q,0,.34))*op
            if u>.002 and s.stamp:
                sw=min(225,max(97,measure(s.stamp,22,'Medium')+30))*sz
                box(c,x0+11*sz,y0-23*sz,sw,39*sz,12*sz,alpha(co if s.branch else DEEP,u*.95))
                centered(c,s.stamp,x0+11*sz+sw/2,y0-4*sz,22*sz,white,'Medium',sw-14*sz,u)
    def open_card(self,c,s,x,y,w,h,sz,q,image):
        # The preview remains on the selected sheet as it opens. The working view
        # can have a different aspect ratio. Use image-space crops, never stretch text.
        dest=self.panels[s.key]
        if q>=.99995:
            pic(c,image,0,0,W,H)
            return
        x1,y1,w1,h1=dest
        if q>.54:
            # Keep a single copy of the live screen, including the taskbar.
            c.save()
            c.clipRRect(sk.RRect.MakeRectXY(R(x1-1,y1-1,w1+2,h1+2),20,20),sk.ClipOp.kDifference,True)
            pic(c,image,0,0,W,H,ss(q,.57,.4))
            c.restore()
        x,y,w,h=(mix(i,k,q) for i,k in zip((x,y,w,h),dest))
        pad=mix(sz*6,9,q);radius=mix(sz*17,19,q)
        if q<.996:
            shadow(c,x-pad,y-pad,w+pad*2,h+pad*2,radius+pad,1-ss(q,.84,.16))
            box(c,x-pad,y-pad,w+pad*2,h+pad*2,radius+pad,white,alpha(s.hue(),.74*(1-ss(q,.5,.26))),4)
        c.save();rc(c,x,y,w,h,radius)
        # Swap the real thumbnail only while the camera is moving.
        if q<.32:
            cover(c,self.frames[s.key],x,y,w,h,0)
        ratio=min(w1/w,h1/h)
        crop=(x1+(w1-w*ratio)*.5,y1+(h1-h*ratio)*.5,w*ratio,h*ratio)
        if q>=.32:pic(c,image,x,y,w,h,1,crop)
        c.restore()
    def paint(self,c,t,d,focus=None,into=None,goal=(0,0,W,H),reverse=False):
        # A long route reads left to right. Pull out for orientation, then enter the chosen live view.
        focus=focus or self.first
        z=sat(t/d); q=ss(z,.827,.173)
        if reverse:q=1-q
        act=self.stops[focus]
        if q>=.99999:
            self.card(c,act,960,542,1,1,True,q=1,image=into,goal=goal)
            return
        back=ss(z,.569,.156)
        anchor=ss(z,.756,.144)
        scale=mix(self.fitted,self.full,back)
        dx=mix(-self.offset,self.offset,fwd(z,.078,.511))*(1-back)
        ax,ay=self.center(act)
        sea(c,t,dx*.08,self.key)
        self.heading(c,t,1-ss(z,.798,.12),focus)
        scale=mix(scale,min(1.22,max(.91,scale*1.35)),anchor)
        dx=mix(dx,ax,anchor)
        dy=ay*anchor
        co={}
        for s in self.stops.values():
            cx,cy=self.center(s)
            ti=.004+(.423 if self.offset>5 else .31)*s.col/max(self.count-1,1)+max(0,s.lane)*.025
            a=soft(z,ti,min(.18,.78/d))
            co[s.key]=(960+(cx-dx)*scale,553+(cy-dy)*scale+28*(1-a),scale*(.925+.075*a),a,ti)
        fade=1-ss(z,.772,.126)
        if fade>.01:
            for a,b in self.links:
                u,v,w,k,l=co[a];m,n,j,g,r=co[b]
                if m<0 or u>W:continue
                junction(c,u+158*w,v,m-158*j,n,ss(z,r-.065,.13),self.stops[b].hue(),k*fade)
            for s in self.stops.values():
                if s.key==focus:continue
                x,y,sw,k,_=co[s.key]
                self.card(c,s,x,y,sw,k*fade,False)
        x,y,sw,k,_=co[focus]
        self.card(c,act,x,y,sw,k,True,q=q,image=into if into is not None and (q>0 or focus not in self.panels) else self.frames[focus],goal=goal)
        a=soft(t,.21,.72)*(1-ss(z,.74,.13))
        if a>.01:
            nx=ss(z,.11,.69)
            line(c,(85,944),(1835,944),alpha(FOG,a*.61),3)
            line(c,(85,944),(1835,944),alpha(SEA,a),5,nx)
            from reel_room import parcel
            parcel(c,85+1750*nx,940,t,a)
            tx(c,self.advice,87,1022,39,OCEAN,'Medium','l',1745,a)

    def jump(self,c,start,end,t,d,src,dst,goal=(0,0,W,H)):
        # Only at an intentional change of task. Never cut through an in-progress operation.
        k=sat(t/d);zoom=1-ss(k,0,.32) if k<.5 else ss(k,.62,.38)
        s=self.stops[start];e=self.stops[end]
        n=s if k<.5 else e;img=src if k<.5 else dst
        progress=ss(k,.18,.56)
        x,y=self.center(s);x2,y2=self.center(e)
        hx=mix(x,x2,progress)
        hy=mix(y,y2,progress)*zoom
        sc=mix(1.18,min(1.,1470/(abs(x2-x)+400),745/(self.lanes*344)),1-zoom)
        sea(c,t,hx*.1,self.key)
        k0=1-ss(zoom,.025,.41)
        tx(c,self.title,83,141,63,DEEP,'Bold','l',1550,k0)
        pts={m.key:(960+(self.center(m)[0]-hx)*sc,552+(self.center(m)[1]-hy)*sc) for m in self.stops.values()}
        for a,b in self.links:
            u,v=pts[a];m,p=pts[b]
            if u>W or m<0:continue
            junction(c,u+153*sc,v,m-153*sc,p,progress if (a,b)==(start,end) else 0,self.stops[b].hue(),k0)
        for m in self.stops.values():
            if m==n:continue
            self.card(c,m,*pts[m.key],sc,k0,m==s or m==e,image=None if self.panels else src if m==s else dst if m==e else None)
        tx(c,e.short+'    /    '+e.title,84,1007,41,e.hue(),'Medium','l',1740,k0)
        self.card(c,n,*pts[n.key],sc,1,True,q=zoom,image=img if zoom or n.key not in self.panels else None,goal=goal)
