"""Two continuous cutaway models for episode 09.

The strip above the model uses the original native settings screens and target
coordinates. The lower-left window holds the owner's game footage, not a view
of the specific distances in the model. This is an illustration, not an
implementation of Minecraft's ticket or ticking algorithm.

Render before mobile_guide.draw(). The clip, subtitle, and music clocks do not
change. The renderer is time-addressable so atlas previews and parallel exports
use exactly the same poses as linear playback.
"""
from functools import lru_cache
from math import cos, sin, exp, pi, radians, hypot, floor
from pen import (alpha, box, centered, curve, dot, ellipse, form, line, mix,
                 paint, path, sat, tx, white, R, pic, sk, loadpic)
from choreography import arrive, glide, group
from reel_room import footage
import cinema
import folio as mat
import mobile_guide as real

_DISTANCE = (10, 2)
_MAP = (10, 14)
_INK = 0xFF16364A
_BLUE = 0xFF1E6384
_MINT = 0xFF007369
_FAINT = 0xFF5A7484
_FIRE = 0xFFC04A24
_GOLD = 0xFFFFB24A
_UNKNOWN = 0xFFDEE6E8
_CREAM = 0xFFFFFCED

# Stills and control rectangles are in source pixels. The first real switch
# controls DH, not local mapping. In the second image the bottom row is stop /
# turn on sync. It must not be framed as the button for a one-off preload.
_PLATES = {
    _DISTANCE: tuple(
        real.Window('stills/shot-10-02.png',(494,138+54*j,1320,49),
                    aperture=(461,122,1430,130))
        for j in range(2)),
    _MAP: (real.Window('../../MC-demo/screenshots/switches.png',
                       (488,187,1379,57),aperture=(460,121,1430,182)),
           real.Window('../../MC-demo/screenshots/offline-map.png',
                       (416,365,359,70),aperture=(378,285,1163,156)))
}


def _ramp(t, at, duration):
    return glide((t-at)/duration)


def _ease_text(c, t, text, x, y, sz, col, wt='Bold', width=560, start=0, end=None):
    a=arrive(t,start,.43)
    d=0 if end is None else _ramp(t,end-.26,.26)
    tx(c,text,x,y+14*(1-a)-12*d,sz,col,wt,'l',width,a*(1-d))


def _sky(c, i, key, j, t, age, remain, fr):
    mat.bed(c,i.ch,t)
    if key==_DISTANCE:
        hint=('渲染距离 8','单人世界的模拟距离 6')[j]
        accent=(_BLUE,_MINT)[j]
    else:
        hint=('只用本地小地图','进服前预载周边')[j]
        accent=(_BLUE,_MINT)[j]
    mat.head(c,i,i.heading,hint,i.role,'实拍参照 · 原理示意',t,0,fr/i.frames)
    # Never pan the focus ring independently of its captured pixels.
    y=135+12*(1-arrive(t,0,.42))
    real._real(c,_PLATES[key][j],age,(69,y,1782,165),left=remain,
               accent=accent,animate=False)
    mat.card(c,62,325,1796,529,34,white,1,1.1)


@lru_cache(maxsize=1024)
def _land(x,z):
    """The same piece of coast and landmarks appear in both shots."""
    tide=z+2.2+1.44*sin(x*.61+.5)+.3*cos(x)
    water=tide<0 and (x<3 or z<-3)
    grass=.15+.034*sin(x*.77+z)*cos(.66*z)
    crest=(1.02*exp(-((x+4)**2+(z-4.6)**2)/6.7)
           +.52*exp(-((x-3.4)**2+(z-6.3)**2)/10.8)
           +.61*exp(-((x-11)**2+(z-4)**2)/6.7))
    if water:
        h=.015
        light=0xFF71CAE0 if tide> -1.5 else 0xFF4CA9CC
        active=0xFF2798B7
        flat=0xFF69C2DA
    elif tide<.94 and (x<2 or z<-2):
        h=.106
        light=0xFFF0E4BD
        active=0xFFF1D58A
        flat=0xFFF0DEAE
    else:
        h=grass+round(crest*6)*.16
        light=0xFFB0D6DF if crest<.32 else 0xFF8FBBCB
        active=0xFF57C5AD if crest<.32 else 0xFF2BA394
        flat=0xFF99D9C0 if crest<.32 else 0xFF5AB6A2
    tint=.124*(.5+.5*sin(132.752*x+948.16*z))
    colors=tuple(mat.pair(v,white,tint) for v in (light,active,flat))
    # Pines stay outside the character lane. The little mountains are folded
    # paper silhouettes anchored to the same tile as the later map contour.
    pine=(not water and tide>=1 and (z>=2 or x<-2) and
          (37*x+43*z+x*z*3)%17 in (0,2,11))
    return h,*colors,water,pine


class Projection:
    """Left-handed paper stage. Coordinates are measured in diagram tiles."""
    def __init__(self, t, player=0, flatten=0, is_map=False):
        self.flat=flatten
        self.x=1275
        self.y=mix(595,587,flatten)
        self.focus=player*.90 if not is_map else 0
        turn=radians(29+4*sin(t*.40-.7))*(1-flatten)
        self.size=mix(44.2,38.5,flatten)
        self.xu,self.xv=cos(turn)*self.size,-sin(turn)*self.size
        slope=mix(.385+.014*sin(t*.64),.97,flatten)
        self.yu,self.yv=self.xv*slope,-self.xu*slope
        self.ys=self.size*mix(1.03,.055,flatten)
        self.is_map=is_map

    def __call__(self,x,z,h=0):
        x-=self.focus
        return self.x+self.xu*x+self.xv*z,self.y+self.yu*x+self.yv*z-h*self.ys

    def quad(self,x0,x1,z0,z1,h):
        return (self(x0,z1,h),self(x1,z1,h),self(x1,z0,h),self(x0,z0,h))


def _poly(c, pts, hue):
    if hue>>24:
        c.drawPath(path(pts,True),paint(hue))


def _shadow(c,cam,x0,x1,z0,z1,a):
    if a<.01:return
    # Five translucent wide rims approximate an area-light contact shadow.
    p=path(cam.quad(x0,x1,z0,z1,-.43),True)
    c.save()
    c.translate(0,8-3*cam.flat)
    for lw,op in ((39,.018),(26,.028),(17,.04),(9,.05),(3,.065)):
        c.drawPath(p,paint(alpha(_INK,op*a),lw))
    c.drawPath(p,paint(alpha(_INK,.13*a)))
    c.restore()


def _tree(c,X,Y,s,a=1):
    if s<.06 or a<.02:return
    ellipse(c,X+3*s,Y,12*s,4*s,alpha(_INK,.18*a))
    line(c,(X,Y),(X,Y-15*s),alpha(0xFF765D44,a),2.6*s)
    for i in (0,1):
        h=Y-(7+11*i)*s
        x=(11-2*i)*s
        peak=(X,h-24*s+4*i*s)
        _poly(c,[(X-x,h),peak,(X+1,h+3*s)],alpha(0xFF168F83,a))
        _poly(c,[(X,h+3*s),peak,(X+x,h)],alpha(0xFF126865,a))
        _poly(c,[(X-x,h),(X,h+3*s),(X+x,h),(X,h+6*s)],alpha(0xFF145353,a))


def _tile(c,cam,x0,x1,z0,z1,h,col,a=1):
    surface=cam.quad(x0,x1,z0,z1,h)
    if cam.flat<.992:
        floor_y=-.40
        deep=mat.pair(col,_INK,.49)
        side=mat.pair(col,_INK,.28)
        corner=cam(x0,z0,floor_y)
        _poly(c,[surface[0],surface[3],corner,cam(x0,z1,floor_y)],alpha(deep,a))
        _poly(c,[surface[3],surface[2],cam(x1,z0,floor_y),corner],alpha(side,a))
    _poly(c,surface,alpha(col,a))


def _surface_height(x,z):
    """Continuously follow the paper rather than snapping at tile edges."""
    X,Z=floor(x),floor(z)
    u,v=glide(x-X),glide(z-Z)
    return mix(mix(_land(X,Z)[0],_land(X+1,Z)[0],u),
               mix(_land(X,Z+1)[0],_land(X+1,Z+1)[0],u),v)


def _pin(c,cam,x,z,t,show,trail=0):
    """Locator and its ground ripple move in world space, never screen space."""
    if show<.005:return
    h=_surface_height(x,z)
    if cam.is_map:h=mix(h,.15,cam.flat)
    X,Y=cam(x,z,h)
    u=(t*.685)%1
    a=show
    ellipse(c,X,Y,13+26*u,(6+10*u)*(1+.68*cam.flat),None,alpha(white,.9*a*(1-u)),2)
    ellipse(c,X,Y,15,7*(1+.65*cam.flat),alpha(_FIRE,.4*a),alpha(white,.92*a),2)
    c.save()
    c.translate(X,Y-3-14*(1-a)-1.45*sin(trail*pi*2))
    c.scale(a,a)
    # Outline painted in one pass, so the tip and the head share the same edge.
    pts=[(0,0),(-8,-9,-30,-32,-30,-49),
         (-30,-89,30,-89,30,-49),(30,-32,8,-9,0,0)]
    form(c,pts,_FIRE,white,2.6)
    centered(c,'你',0,-51,30,white,'Bold')
    c.restore()


def _lamb(c,cam,t,x,z,walk,a):
    """A soft paper toy. No game models, textures or UI are synthesized."""
    if a<.001:return
    X,Y=cam(x,z,_surface_height(x,z))
    stride=t*10.8
    c.save()
    c.translate(X,Y-6*(1-a))
    c.scale(a,a)
    ellipse(c,4,0,36,9,alpha(_INK,.22))
    # Pair the foreleg on one side with the opposite hind leg.
    for i,foot in enumerate((-18,-8,10,20)):
        p=stride+(0 if i in (0,3) else pi)
        down=-1-5.4*max(0,sin(p))*walk
        line(c,(foot,-20),(foot+walk*cos(p)*7,down),_INK if i%2 else _FAINT,4.4)
    c.translate(0,-2.7*walk*abs(sin(stride)))
    ellipse(c,23,-29,11,10,white,_INK,1.4)
    ellipse(c,-1,-28,29,19,_CREAM,_INK,1.7)
    wool=((-15,-41,12),(-4,-45,13),(11,-42,12),(21,-35,8))
    for dx,dy,r in wool:
        dot(c,dx,dy,r+2.2,_INK)
    ellipse(c,-1,-28,27,17,_CREAM)
    for dx,dy,r in wool:
        dot(c,dx,dy,r,white)
    ellipse(c,-25,-31,13,16,_INK)
    ellipse(c,-35,-40,9,4,_INK)
    dot(c,-28,-34,2.5,white)
    ellipse(c,-24,-46,12,7,white)
    c.restore()


# A single, rounded walk. Map coverage is determined by distance to the
# walked path, never by the camera aperture or the state of the DH switch.
def _road(u):
    return -6.5+13*u, .15+2.4*sin(2*pi*u-.74)-.73*sin(4*pi*u+.13)


_ROAD=tuple(_road(k/88) for k in range(89))


@lru_cache(maxsize=512)
def _nearest(x,z):
    d,k=min(((x-px)**2+(z-pz)**2,k) for k,(px,pz) in enumerate(_ROAD))
    return d**.5,k/88


def _storyboard(c,cam,t,count,place,warm):
    # As the viewer walks, newly visible columns appear on the leading edge
    # and columns drop out behind. Camera and player have separate positions.
    r=count+.5
    _shadow(c,cam,place-r,place+r,-r,r,arrive(t,.13,.6))
    spans={}
    for z in range(8,-9,-1):
        for x in range(floor(place)+10,floor(place)-10,-1):
            dx=abs(x-place)
            ring=max(dx,abs(z))
            a=sat(r+.5-ring)
            if a<.005:continue
            h,col,near,flat,sea,pine=_land(x,z)
            inside=sat(7-ring)
            on=inside*warm
            color=mat.pair(col,near,on)
            if not sea and warm>0:
                color=mat.pair(color,0xFF86A6BC,(1-inside)*warm*.45)
            x0,x1=max(place-r,x-.488),min(place+r,x+.488)
            z0,z1=max(-r,z-.488),min(r,z+.488)
            if x1<=x0 or z1<=z0:continue
            lift=.24*(1-a)
            _tile(c,cam,x0,x1,z0,z1,h-lift,color)
            if pine or sea and (x+z*5)%11==0:
                spans[x,z]=(pine,h,a)
    # Render a small number of delicate features only after opaque surfaces.
    for (x,z),(pine,h,a) in spans.items():
        xx,yy=cam(x,z,h)
        if pine:_tree(c,xx,yy,(.63+.072*((x+2*z)%6))*a,a)
        elif a>.85:
            line(c,(xx-5,yy+1),(xx+5,yy-2),alpha(white,.55+.24*sin(t*3+x+z)),1.1)
    # The color front reaches the visual threshold just as it reaches the toy.
    if warm>.01:
        d=6.48
        pts=cam.quad(place-d,place+d,-d,d,.16)
        pulse=alpha(white,warm*.98)
        curve(c,[*pts,pts[0]],pulse,2.75)
        curve(c,[*pts,pts[0]],alpha(_MINT,warm),1.1)


def _measure(c,cam,player,near,qty,heading):
    """Orange beads on the measured axis, one per world-space diagram cell."""
    end=min(qty,8)
    if end<=player+.02:return
    def point(v):
        return cam(player+cos(heading)*(v-player),sin(heading)*(v-player),.24)
    p0=point(player)
    p1=point(end)
    line(c,p0,p1,white,6)
    line(c,p0,p1,_BLUE if not near else _MINT,2.8)
    for k in range(1,9):
        u=sat((end-k+.12)*3)*sat((k-player)*2)
        if u>.02:dot(c,*point(k),5.5*u,_BLUE if not near else _MINT,white,1.6)


def _watch(pl,c,t,age,count):
    """Unveil more of a real vista as the diagram expands to eight tiles.

    For simulation the first-person shot rolls forward at its own frame rate.
    The player on the right is a qualitative guide. Neither the view nor the
    sheep is presented as a benchmark or measurement of the server.
    """
    walking=age>=0
    reel=pl.vid(footage('1120-sea-walk' if walking else 'street-wide'))
    u=max(0,age-1.46) if walking else t
    shot=reel(round(u*reel.fps))
    x,y,w,h=125,438,520,215
    srcw=shot.width()
    srch=srcw*h/w
    top=(shot.height()-srch)*(.55 if walking else .57)
    group(c,arrive(t,0,.47),y=23,anchor=(385,549),scale=.045)
    mat.card(c,x-3,y-3,w+6,h+6,20,white,1,.84)
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(x,y,w,h),17,17),True)
    pic(c,shot,x,y,w,h,src=(0,top,srcw,srch))
    if not walking and count<8:
        # Reveal the foreground before the distant horizon. A horizontal
        # widening would look like the player was changing field of view.
        for k in range(8):
            opaque=1-glide(count-k)
            if opaque<=.002:continue
            sy=y+h-(k+1)*h/8
            box(c,x,sy,w,h/8+.17,0,alpha(0xFFEBF4F6,.87*opaque))
    c.restore()
    c.restore()


def _distance(pl,c,t,split):
    age=t-split
    count=8*_ramp(t,-.24,4.46)
    player=4*_ramp(age,1.44,4.3)
    warm=_ramp(age,.12,1.33)
    active=_ramp(player,1.4,.26)
    cam=Projection(t,player)
    _storyboard(c,cam,t,count,player,warm)
    # The sheep is visible before entering simulation range. It walks on a
    # small arc so the endpoints of the ruler stay on the pin and the sheep.
    walking=max(0,age-3.30)
    heading=.26*(1-cos(walking*1.44))*active
    _measure(c,cam,player,active>.5,count,heading)
    x=player+cos(heading)*(8-player)
    z=sin(heading)*(8-player)
    a=arrive(t,3.56,.58)
    _lamb(c,cam,walking,x,z,abs(sin(walking*1.44))*active,a)
    _pin(c,cam,player,0,t,arrive(t,.01,.56),player)
    # The number and the ruler are attached to the *same* world coordinate.
    q=max(0,count-player)
    amount=floor(q+.5)
    hue=_MINT if age>=0 else _BLUE
    if age<0:
        _ease_text(c,t,'从脚下向外看',125,405,39,_INK,end=split)
    else:
        _ease_text(c,age,'你和小羊相隔',125,405,39,_INK)
    opacity=arrive(t,.66,.4)
    tx(c,str(amount),436,414,84,hue,'Bold',op=opacity)
    tx(c,'个区块',503,405,42,_INK,'Medium',op=opacity)
    _watch(pl,c,t,age,count)
    # Each segment is a cross-section of the row in the model to the right.
    for k in range(8):
        x=130+k*66
        s=arrive(t,.14+k*.075,.4)
        ink=mat.pair(_BLUE,_MINT,warm) if k<6 else _BLUE
        box(c,x,677,56,19,7,alpha(0xFFCCDCE0,s))
        fill=56*sat(q-k)
        if fill>.01:box(c,x,677,fill,19,7,alpha(ink,s))
    if warm>.01:
        x=521
        line(c,(x,662),(x,706),alpha(_MINT,warm),3)
        centered(c,'模拟距离 6',x,728,32,_MINT,'Bold',245,warm)
    if age<0:
        _ease_text(c,t,'一格代表一个区块',126,787,37,_FAINT,'Medium',start=.32,end=4.42)
        _ease_text(c,t,'最外一圈的小羊也看得见',126,787,37,_BLUE,
                   start=4.42,end=split)
    else:
        change=3.32
        _ease_text(c,age,'看得见，还没进入活动范围',126,800,36,_BLUE,end=change)
        _ease_text(c,age,'走近后，小羊开始活动',126,800,39,_MINT,start=change)


def _map_surface(c,cam,t,age,progress):
    flat=cam.flat
    rx=8.5+3*flat
    rz=8.5-2*flat
    # Keep the stage inside the same sheet as it rotates from axonometric to
    # plan view. The whole contour, including the far ridge, is a continuous shot.
    fit=min(1,(210+15*flat)/(abs(cam.yu)*rx+abs(cam.yv)*rz))
    cam.xu*=fit;cam.xv*=fit;cam.yu*=fit;cam.yv*=fit
    _shadow(c,cam,-rx,rx,-rz,rz,1)
    for z in range(8,-9,-1):
        if abs(z)>rz+.48:continue
        for x in range(11,-12,-1):
            x0,x1=max(-rx,x-.488),min(rx,x+.488)
            z0,z1=max(-rz,z-.488),min(rz,z+.488)
            if x1<=x0 or z1<=z0:continue
            h,col,near,carto,sea,pine=_land(x,z)
            dist,u=_nearest(x,z)
            known=sat(3.02-dist)*_ramp(progress-u,-.06,.055)
            # As a sheet arrives from the left, fill blank tiles only.
            # The already-traveled route never gets replaced or displaced.
            d=hypot(x+11,z*.86)
            arrival=1.33+d*.165+.04*((x+3*z)%4)
            fill=arrive(age,arrival,.52)
            up=_ramp(age,arrival-.25,.3)*(1-fill)*(1-known)
            pulse=4*fill*(1-fill)*(1-known)
            mapcol=mat.pair(_UNKNOWN,carto,max(known,fill))
            mapcol=mat.pair(mapcol,_GOLD,pulse*.79)
            color=mat.pair(near,mapcol,flat)
            _tile(c,cam,x0,x1,z0,z1,h,color)
            if pine:
                X,Y=cam(x,z,h)
                _tree(c,X,Y,.73*(1-flat),1-flat)
            if up>.005:
                # Page fragments briefly lift before settling into unknown tiles.
                pts=cam.quad(x0,x1,z0,z1,h)
                _poly(c,[(u+3*up,v-22*up) for u,v in pts],alpha(carto,.83*up))


def _map_path(c,cam,u,t):
    x,z=_road(u)
    points=(*_ROAD[:1+int(u*88)],(x,z))
    pts=[cam(X,Z,mix(_surface_height(X,Z)+.15,.26,cam.flat)) for X,Z in points]
    if len(pts)>1:
        curve(c,pts,white,10)
        curve(c,pts,_FIRE,5.5)
    dot(c,*pts[0],8,_FIRE,white,3)
    _pin(c,cam,x,z,t,arrive(t,.05,.56),u*7)


def _archive(c,cam,age):
    """A relief stack passes colored pieces to empty slots on the flat map."""
    a=arrive(age,.04,.66)
    c.save()
    c.translate(340,533+22*(1-a))
    c.scale(.92+.08*a,.92+.08*a)
    for j in range(2,-1,-1):
        y=31*j
        p=arrive(age,.03+.085*(2-j),.50)
        if p<=.002:continue
        y-=23*(1-p)
        rim=[(-187,y-10),(-29,y-88),(187,y+4),(29,y+82)]
        _poly(c,[rim[0],rim[3],(29,y+98),(-187,y+6)],alpha(_BLUE,p))
        _poly(c,[rim[3],rim[2],(187,y+20),(29,y+98)],alpha(_INK,p))
        _poly(c,rim,alpha(0xFFC1DBDE,p))
        if j:
            for k in range(3):
                dot(c,-158+10*k,y+9+4.3*k,2.6,alpha(_GOLD if not k else white,p))
        else:
            def paper(x,z):
                return (-187+x*216/6+z*158/4, y-10+x*92/6-z*78/4)
            for x in range(6):
                for z in range(4):
                    tile=(paper(x,z),paper(x+.96,z),paper(x+.96,z+.96),paper(x,z+.96))
                    clr=_land(x*4-10,z*3-5)[3]
                    _poly(c,tile,alpha(clr,p))
    c.restore()
    # Direction matters: these pieces travel from the server towards empty
    # squares. The orange path on the local map never leaves the player's side.
    for k,z in enumerate((0,2,-2,3,-4,5)):
        u=_ramp(age,.49+.15*k,.95)
        if not 0<u<1:continue
        X,Y=cam(-11,z,.15)
        x=mix(487,X,u)
        y=mix(544,Y,u)-sin(pi*u)*59
        op=glide(u*5)*glide((1-u)*6)
        c.save()
        c.translate(x,y)
        c.rotate(24*(1-u))
        half=mix(14,17,u)
        color=_land(-11,z)[3]
        box(c,-half,-half,2*half,2*half,3,alpha(color,op),alpha(_MINT,op),1.8)
        c.restore()


def _map(pl,c,t,split):
    age=t-split
    progress=_ramp(t,.72,6.78)
    flat=_ramp(t,1.85,3.04)
    cam=Projection(t,flatten=flat,is_map=True)
    _map_surface(c,cam,t,age,progress)
    _map_path(c,cam,progress,t)
    # A physical side view of the same relief flattens to the walking trace.
    # This makes the distinction visible even at phone-screen playback size.
    if age<0:
        _ease_text(c,t,'DH 用来显示远山',125,420,44,_INK,end=3.05)
        _ease_text(c,t,'关掉 DH 远景',125,420,44,_INK,start=3.05,end=split)
    else:
        _ease_text(c,age,'从服务器补齐地图',125,420,44,_INK)
        _ease_text(c,age,'进服前可以先预载',125,757,40,_MINT,end=3.84)
        _ease_text(c,age,'进服后也能手动下载',125,757,40,_MINT,start=3.84)
        _archive(c,cam,age)
        return
    # Reveal a second real source, without implying these are the same
    # coordinates. No location, test account, extra menu or controls appear.
    x,y,w,h=125,454,520,246
    vis=arrive(t,.05,.54)*glide(-age/.38)
    if vis<.001:return
    group(c,vis,y=18,anchor=(385,577),scale=.04)
    mat.card(c,x-3,y-3,w+6,h+6,20,white,1,.89)
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(x,y,w,h),17,17),True)
    scroll=_ramp(t,2.44,1.12)
    if scroll<1:
        film=pl.vid(footage('valley-heart'))
        a=film(round(t*film.fps))
        span=a.width()*h/w
        pic(c,a,x,y,w,h,src=(0,(a.height()-span)*.27,a.width(),span))
    if scroll>0:
        c.save()
        c.clipRect(R(x,y,w*scroll,h),True)
        # The map in the client is a different location. Keep the original
        # visited trails and black gaps intact. The camera follows a trail.
        img=loadpic('stills/shot-10-21.png')
        q=_ramp(t,3.36,4.5)
        sx=mix(99,178,q)
        sy=mix(81,151,q)
        span=mix(425,332,q)
        pic(c,img,x,y,w,h,src=(sx,sy,span,span*h/w))
        c.restore()
        if scroll<1:
            line(c,(x+w*scroll,y),(x+w*scroll,y+h),white,5)
    c.restore()
    c.restore()
    _ease_text(c,t,'看小屋背后的山脊',125,774,39,_BLUE,start=.23,end=2.84)
    _ease_text(c,t,'本机地图仍会记录足迹',125,774,39,_MINT,start=3.05,end=split)


def draw(pl,b,c,fr):
    """True exactly for source 10/02 and 10/14 in the ninth guide."""
    if getattr(pl.i,'episode','')!='09' or pl.k not in _PLATES:
        return False
    from director import subtitle
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    split=i.local[1]/60
    c.save()
    try:
        _sky(c,i,pl.k,j,t,age,span-age,fr)
        if pl.k==_DISTANCE:_distance(pl,c,t,split)
        else:_map(pl,c,t,split)
    finally:c.restore()
    subtitle(c,i,fr,False)
    return True
