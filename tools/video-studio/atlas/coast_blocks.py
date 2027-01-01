"""Motiquies coastline and freight markers. All shapes are original geometry.
This small landscape runs behind the route, never over a recorded application.
"""
from pen import *
from functools import lru_cache
def block(c,x,y,u,h,top=0xff92cf9b,a=0xff887150,b=0xffba926b,op=1.):
    n=u*.51
    face=lambda p,col:form(c,p,alpha(col,op),None,0)
    face([(x-u,y),(x,y+n),(x,y+n+h),(x-u,y+h)],b)
    face([(x,y+n),(x+u,y),(x+u,y+h),(x,y+n+h)],a)
    face([(x-u,y),(x,y-n),(x+u,y),(x,y+n)],top)
def grass(c,x,y,u,h,k=0,op=1.):
    block(c,x,y,u,h,0xffb7d18a,0xff87694f,0xffbe9477,op)
    block(c,x,y-1,u,u*.19,(0xff8dcea2,0xffaad686,0xff78c9a3)[k%3],0xff529282,0xff6bac7c,op)
    if u>13 and k%4:
        for n in (1,2):
            dx=u*(.45 if n==1 else -.32)
            block(c,x+dx,y-1-u*.1,u*.145,1,0xffc6eb9a,0xff9ccb8a,0xff86bf80,op*.78)
def spruce(c,x,y,u,op=1.):
    block(c,x,y-u*1.66,u*.165,u*1.67,0xffb08057,0xff61494b,0xff986e51,op)
    for i,v in enumerate((.88,.74,.46,.23)):
        block(c,x,y-u*(1.06+.52*i),u*v,u*.51,
              (0xff56c39c,0xff49b896,0xff6bc4a6,0xffa3dfac)[i],
              (0xff237b73,0xff227b75,0xff2c9485,0xff34937b)[i],
              (0xff36978a,0xff369b86,0xff48aa8e,0xff59bb90)[i],op)
def beacon(c,x,y,u,on=1.,op=1.):
    for i,v in enumerate((.79,.66,.61,.60,.56)):
        col=(0xfffaf2d4,0xff93bdc4,0xfffaf7e5) if i%2==0 else (0xfff8aa76,0xffba6447,0xffdd8050)
        block(c,x,y-u*(.53+.52*i),u*v,u*.54,*col,op)
    block(c,x,y-2.7*u,u*.88,u*.19,0xff6e9898,0xff274954,0xff345a5c,op)
    light=rgb(0xff4b757d,0xffffd060,on)
    block(c,x,y-3.4*u,u*.49,u*.66,0xfffff4c9,light,rgb(light,white,.43),op)
    block(c,x,y-3.58*u,u*.76,u*.19,0xff417f87,0xff174353,0xff286375,op)
    block(c,x,y-3.98*u,u*.41,u*.42,0xff629fa2,0xff275b68,0xff366e79,op)
    if on>.001:
        haze(c,x,y-2.98*u,1.05*u,.7*u,0xffffe996,op*.57*on)

@lru_cache(4)
def _bank(side):
    b,s,c=surface(652,528);c.clear(0)
    # An original miniature harbour. The sunlit faces always point to the same side.
    for i in range(9):
        for j in range(9):
            if (i-4)**2+(j-4)**2>22:continue
            x=326+(i-j)*44;y=115+(i+j)*21
            pale=((i*29+j*31)%6)
            block(c,x,y+24,44.4,14,(0xff80dbe1,0xffa3e4e7,0xff8dd4e0)[pale%3],0xff579cba,0xff6db8ca)
    for i in range(7):
        for j in range(7):
            d=1.11*(i-3)**2+(j-3)**2+((i*51+j*19+side)%4-2)*.74
            if d>10.6:continue
            x=326+(i-j)*43;y=168+(i+j)*21
            if d>=7.2:
                block(c,x,y+1,43.4,29,0xffffe0a1,0xffc3a268,0xffd5b77d)
                continue
            grass(c,x,y-18,43.45,47,i+3*j+side)
            if (i,j) in ((1,3),(2,2),(3,1)) and (side==0 or i==1):spruce(c,x,y-22,34+(i*17+j*5)%19)
            if (i,j)==(3,3):
                if side:beacon(c,x,y-18,40)
                else:spruce(c,x,y-19,69)
            if (i,j)==(3,5):spruce(c,x,y-15,31)
    return s.makeImageSnapshot()
def coast(c,t,dx=0,op=1.):
    # Composition leaves the centre clear for the route. Islands move at
    # different speeds when the map pans, without changing the diagram.
    for i in (0,1):
        k=gate(t,.014+.08*i,.74+.09*i)
        if not k:continue
        s=1 if i==1 else -1
        w=526 if i==1 else 452
        x=(1756 if i else 117)-dx*(.47+.3*i)+s*(1-k)*66
        y=(544 if i==1 else 590)+24*(1-k)+2.5*sin(t*.8+.3*i)
        for j in range(3):
            cx=x+(j-1)*116
            yy=y+223+j*17
            length=138+32*sin(t*.8+j)
            line(c,(cx-length*.5,yy),(cx+length*.5,yy),alpha(0xff56c9cf,(.16-.024*j)*op*k),4)
        pic(c,_bank(i),x-w*.5,y-26,w,None,(.46 if i else .37)*op*k)
        if i:
            a=.36+.4*(.5+.5*math.sin(t*1.1))
            haze(c,x,y+92,61,38,0xfffff5cb,a*op*k)
    # A pair of stepped clouds gives scale without putting shapes under the heading.
    for n,(x,y,u) in enumerate(((134,244,16),(1539,264,12))):
        x=x+sin(t*.17+n)*41-dx*.19
        for i,(v,w) in enumerate(((1,3),(2,2),(4,3),(3,4),(2,3),(1,2))):
            for k in range(v):
                c.drawRect(R(x+i*u*1.62,y-k*u,u*1.635,u),paint(alpha(white,.55*op)))
def car(c,x,y,p,tint=0xff167781,sz=1.,op=1.,tilt=0.):
    if op<.01:return
    c.save();c.translate(x,y);c.rotate(tilt);c.scale(sz,sz)
    # A two-axle inspection cart and one cube of cargo.
    box(c,-28,-26,56,30,6,alpha(white,op))
    block(c,0,-33,19,19,rgb(tint,white,.46),rgb(tint,0xff092832,.12),tint,op)
    def panel(x,y,w,h,col):
        c.drawRect(R(x,y,w,h),paint(alpha(col,op)))
    panel(-23,-22,46,20,0xff143d49);panel(-26,-25,52,7,0xff245262)
    panel(-21,-22,42,3,0xffb4d8db);panel(-16,-16,32,8,0xff57818a)
    panel(-16,-18,10,4,0xff96c7c9)
    for dx in (-13,13):
        dot(c,dx,0,7,alpha(0xff153943,op),alpha(white,op),1)
        dot(c,dx+math.cos(p*3.)*1.5,math.sin(p*3.)*1.5,2.7,alpha(0xffaff7df,op))
    c.restore()
def track(c,p,q,tint,op,xspan):
    # Rails use screen-space sleepers so even the smallest route remains legible.
    if op<.001 or xspan<42:return
    m=sk.PathMeasure(p,False);d=m.getLength()
    a=min(1,xspan/96)*op
    step=max(15, min(23,d/5))
    if d<20:return
    stroke(c,p,alpha(white,.96*a),18)
    for j in range(int((d-12)/step)+1):
        point,tangent=m.getPosTan(float(j*step+6))
        x=point.x();y=point.y(); txv=tangent.x();ty=tangent.y()
        line(c,(x+ty*8,y-txv*8),(x-ty*8,y+txv*8),alpha(rgb(0xffa1bfc2,tint,.46 if j*step<d*q else .04),a),2.7)
    stroke(c,p,alpha(0xffa1c6c9,a),9.7)
    if q>.001:stroke(c,p,alpha(tint,a),10.1,q)
    stroke(c,p,alpha(0xffeafaf7,a),2.9)
    if .005<q<.995:
        point,tan=m.getPosTan(q*d)
        rise=min(gate(q,0,.15),gate(1-q,0,.12))
        dot(c,point.x(),point.y(),7,alpha(white,a),alpha(tint,a),2.1)
