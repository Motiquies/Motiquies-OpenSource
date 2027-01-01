"""Local illustrations for four non-video frames in the mobile guide.

The left-hand plate is always an unaltered source screenshot. Insets are cut
from the same captures using native pixel bounds. No chat or launcher controls
are fabricated. All motion depends only on the current frame.
"""
from functools import lru_cache
from pen import (R, alpha, arrow, box, centered, curve, dot, line, loadpic,
                 measure, mix, pic, sat, sk, surface, tx, white)
from choreography import arrive, glide, group, words
import cinema
import folio as mat
from reel_room import footage

SEA = 0xFF00776D
IND = 0xFF315F9D
OCH = 0xFFA6610D
INK = mat.deep
SUB = mat.slate
SOFT = 0xFFEDF8F6
PLATE = (65, 152, 1098, 697)
MID = 1530


def _start(pl,c,fr,kind):
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    mat.bed(c,i.ch,t)
    mat.head(c,i,i.heading,i.keys[j],i.role,kind,t,0,fr/i.frames)
    return t,i.local[1]/60,age,span


def _inter(a,b,q):
    return tuple(mix(l,r,q) for l,r in zip(a,b))


def _pass(t,begin,end,up=.34,down=.22):
    return arrive(t,begin,up)*glide((end-t)/down)


def _plate(c,img,source,dest,r=15,sharp=False):
    """Source and destination rectangles have the same aspect."""
    c.save()
    try:
        if r:
            c.clipRRect(sk.RRect.MakeRectXY(R(*dest),r,r),True)
        if sharp:
            c.drawImageRect(img,R(*source),R(*dest),
                sk.SamplingOptions(sk.FilterMode.kNearest))
        else:pic(c,img,*dest,src=source)
    finally:c.restore()


def _from(c,img,source,x,y,w,r=14,sharp=False):
    h=w*source[3]/source[2]
    dest=x-w/2,y-h/2,w,h
    _plate(c,img,source,dest,r,sharp)
    return dest


def _screen(c,img,t,moves,slot=PLATE):
    """A single continuous source camera. Knots are timing, framing and ROI.

    Each ring is placed via the very same pose as its source. A ring has faded
    before a distant pan begins and never floats outside the screenshot.
    """
    w,h=img.width(),img.height()
    pose=cinema.aspect(w,h,slot)
    for at,span,target,crop in moves:
        if t<at:break
        end=cinema.camera(w,h,target,crop,slot,cap=3.1)
        pose=cinema.blendpose(pose,end,glide((t-at)/span))
    cinema.picture(c,img,pose,w,h,slot)
    return lambda rect:cinema.place(pose,rect)


def _ring(c,project,rect,t,a,b,hue=SEA,slot=PLATE):
    p=project(rect)
    op=_pass(t,a,b)
    if op>.001 and cinema.inside(p,slot,0):
        cinema.atom(c,*p,t-a,op,hue)
    return p


def _sheet(c,t):
    mat.card(c,1205,151,650,699,29,white,arrive(t,0,.37),1.14)


def _label(c,t,text,at,y,sz=35,hue=INK,wt='Bold',mx=586,op=1,x=MID):
    words(c,centered,t,text,x,y,sz,hue,wt,mx,wait=at,op=op,lift=12)


def _link(c,begin,end,t,at,span=.68,hue=SEA):
    """A moving packet on a shallow cubic between two real samples."""
    x,y=begin
    x2,y2=end
    q=glide((t-at)/span)
    if q<=0:return
    curve(c,[(x,y),(x,(y+y2)*.5,x2,(y+y2)*.5,x2,y2)],alpha(hue,.68),3.8,q)
    if q<1:
        dot(c,mix(x,x2,q*q*(3-2*q)),mix(y,y2,.5*q*(3-3*q+2*q*q)),
            7.5,hue,white,3)
    else:dot(c,x2,y2,5,hue)


def _apks(pl,c,fr):
    t,tzip,_,_=_start(pl,c,fr,'版本以官网为准')
    top=loadpic('stills/shot-06-01.png')
    # All three original buttons stay in place throughout. The short part at
    # the end previews the point at which the installed apps meet the ZIP.
    src=(15,76,986,173)
    x,y,w=123,148,1674
    h=w*src[3]/src[2]
    z=w/src[2]
    mat.card(c,x-3,y-3,w+6,h+6,24,white,1,1.11)
    _plate(c,top,src,(x,y,w,h),22)
    def proj(rect):
        l,u,r,v=rect
        return x+(l-src[0])*z,y+(u-src[1])*z,r*z,v*z
    rows=(
        (.21,2.65,(44,165,348,62),389,'启动器','管理整合包，启动游戏',
            '07',(2,3,212,56),SEA),
        (2.65,tzip,(423,165,346,62),962,'渲染器','负责把游戏画面画出来',
            '18',(31,18,399,107),SEA),
        (tzip,8.45,(797,165,172,62),1534,'整合包','保留 .zip 后缀，不要解压',
            '10',(16,18,460,100),IND))
    turn=glide((t-8.03)/.39)
    prior=glide((8.03-t)/.34)
    for j,(a,b,roi,cx,title,info,fn,cut,hue) in enumerate(rows):
        px,py,pw,ph=_ring(c,proj,roi,t,a,b,hue,(x,y,w,h))
        if t<a+.17 or prior<=0:continue
        # Inset cards follow the actual links, with room for the longer
        # "Motiquies Krypton" label instead of a uniform grid of badges.
        group(c,prior,y=-17)
        _link(c,(px+pw/2,py+ph+9),(cx,518),t,a+.22,.56,hue)
        entry=arrive(t,a+.59,.55)
        if entry:
            group(c,entry,y=29,anchor=(cx,673),scale=.07)
            mat.card(c,cx-262,507,524,334,24,white,1,1.17)
            _label(c,t,title,a+.65,559,43,hue,mx=420,x=cx)
            _from(c,loadpic('stills/shot-06-'+fn+'.png'),cut,cx,669,440,15)
            _label(c,t,info,a+.83,779,33,INK,'Medium',481,x=cx)
            c.restore()
        c.restore()
    if turn<=0:return
    group(c,turn,y=43)
    _link(c,(1572,407),(1494,502),t,7.89,.53,IND)
    _link(c,(464,407),(415,502),t,7.95,.57,SEA)
    mat.card(c,126,499,595,341,22,white,1,1.12)
    mat.card(c,1198,499,599,341,22,white,1,1.12)
    _label(c,t,'在 Zalith 里选',7.95,561,41,SEA,x=424)
    _label(c,t,'选下载好的标准 ZIP',7.98,561,41,IND,x=1496)
    _from(c,loadpic('stills/shot-06-08.png'),(1152,308,438,92),424,668,497)
    _from(c,loadpic('stills/shot-06-10.png'),(12,16,462,104),1496,668,500)
    _label(c,t,'两个 APK 都先安装好',8.18,776,32,SUB,'Medium',542,x=424)
    _label(c,t,'等启动器联网补齐模组',8.21,776,32,SUB,'Medium',540,x=1496)
    arrow_op=glide((10.23-t)/.27)
    arrow(c,735,663,1182,663,alpha(IND,arrow_op),5,glide((t-8.68)/.73),15)
    _label(c,t,'导入',8.9,620,35,IND,x=957,op=arrow_op)
    # The real title screen is an outcome preview, not an installer window.
    finish=arrive(t,10.23,.55)
    if finish:
        group(c,finish,y=19,anchor=(958,668),scale=.08)
        mat.card(c,749,523,422,284,22,white,1,1.17)
        _from(c,loadpic('stills/shot-06-28.png'),(855,117,685,253),960,623,389)
        _label(c,t,'装好后才能启动游戏',10.21,750,32,SEA,x=960,mx=398)
        c.restore()
    c.restore()

def _copy(pl,c,fr):
    t,other,age,span=_start(pl,c,fr,'本机剪贴板 · 原理示意')
    img=loadpic(pl.f.file)
    button=pl.f.focus[0]
    command=(641,428,315,64)
    moves=((.39,1.27,button,(34,372,1518,590)),
           (2.32,.98,command,(40,80,1510,811)))
    project=_screen(c,img,t,moves)
    _ring(c,project,button,t,.6,2.34)
    _ring(c,project,command,t,3.18,15.3,IND)
    _sheet(c,t)
    _label(c,t,'示例指令，别照抄数字',.27,205,36,INK)
    # The strip travels from the real command onto the explanation surface.
    # No copy is made until the simulated button highlight has settled.
    cut=(637,420,325,80)
    qb=glide((t-3.42)/.98)
    if qb>0:
        sx,sy,sw,sh=project(cut)
        ew=467
        eh=ew*cut[3]/cut[2]
        dest=_inter((sx,sy,sw,sh),(MID-ew/2,302-eh/2,ew,eh),qb)
        dest=dest[0],dest[1]-76*4*qb*(1-qb),dest[2],dest[3]
        mat.card(c,dest[0]-3,dest[1]-3,dest[2]+6,dest[3]+6,20,white,qb,1.15)
        _plate(c,img,cut,dest,17)
    else:
        _label(c,t,'先点左边的「复制绑定指令」',.46,296,34,SEA,'Medium',555,
               op=glide((3.15-t)/.47))
    # A continuous stem to paste on this machine. The stem withdraws
    # before the cross-device example starts. Keyboard text is a graphic
    # labelled 示例, never a re-created chat field.
    same=glide((other-t)/.38)
    if same:
        group(c,same,y=-10)
        _link(c,(MID,365),(MID,414),t,4.16,.47,SEA)
        _label(c,t,'同一台设备',4.42,458,43,SEA)
        _label(c,t,'电脑按 Ctrl + V',4.63,528,37,INK)
        _label(c,t,'手机长按输入框，选「粘贴」',4.9,586,35,INK)
        c.restore()
    if t>=other:
        u=t-other
        arrive_gap=arrive(u,.09,.57)
        line(c,(1284,399),(1473,399),alpha(IND,.61),3.6,arrive_gap)
        line(c,(1776,399),(1587,399),alpha(IND,.61),3.6,arrive_gap)
        dot(c,1473,399,6,alpha(IND,arrive_gap))
        dot(c,1587,399,6,alpha(IND,arrive_gap))
        _label(c,u,'换设备',.1,396,30,IND)
        _label(c,u,'电脑复制，手机通常收不到',.34,462,36,INK)
        _label(c,u,'用手机照着自己的指令输入',.67,515,32,SEA,'Medium')
        phrase='/mc bind 123456'
        amount=int(sat((u-1.17)/3.98)*len(phrase))
        if u>1.14:
            x=MID-measure(phrase,47,'Bold')*.5
            pos=x
            for n,token in enumerate(phrase):
                w=measure(token,47,'Bold')
                if n<amount:
                    tx(c,token,pos,604,47,IND if n>8 else INK,'Bold')
                if n==amount:
                    box(c,pos,562,3,48,1.5,SEA)
                pos+=w
    line(c,(1256,654),(1804,654),0xFFD9E7EA,2,glide((t-.44)/.62))
    _label(c,t,'发到 QQ 正式群或 Discord 的 #bot-calls',.64,716,31,INK,'Medium',579)
    _label(c,t,'QQ 群里看「琉光CaS」的回复',.79,787,32,SEA,'Bold',573)


# Coordinates measured on the supplied 1600 x 900 JEI screenshot. A whole
# recipe row is preserved: the bowl above and water bucket below the pot
# belong to this particular recipe. Nothing is synthesized from game files.
_RAW=(554,457,162,166)
_POT=(734,429,151,195)
_BOWL=(907,444,59,51)
_OUT=(936,559,60,62)


def _tile(c,img,rect,x,y,w,at,t,caption,hue=INK,label_y=None):
    q=arrive(t,at,.55)
    if q<=0:return
    group(c,q,y=24,anchor=(x,y),scale=.09)
    _from(c,img,rect,x,y,w,12,True)
    if caption:
        _label(c,t,caption,at+.12,label_y or y+w*rect[3]/rect[2]/2+38,
            30,hue,mx=237,x=x)
    c.restore()


def _recipe(pl,c,fr):
    t,detail,_,_=_start(pl,c,fr,'JEI 实拍 · 同一张配方')
    img=loadpic(pl.f.file)
    category,row=pl.f.focus
    moves=((.34,1.25,category,(462,90,680,605)),
           (1.79,.97,row,(464,288,655,403)),
           (5.41,1.02,category,(479,92,620,552)),
           (detail-.14,.93,row,(489,369,565,303)))
    project=_screen(c,img,t,moves)
    _ring(c,project,category,t,.73,1.88)
    _ring(c,project,category,t,6.12,detail-.04)
    _ring(c,project,row,t,detail+.57,detail+1.16)
    # Letter examples are diagrams of opposite lookup directions. Do not
    # purport to show the U view while the captured R page is on-screen.
    _sheet(c,t)
    one=glide((detail-t)/.33)
    if one:
        group(c,one,y=-16)
        _label(c,t,'鼠标指着物品，再按键',.2,222,38)
        _tile(c,img,_RAW,1356,386,140,.39,t,'原料',label_y=511)
        _tile(c,img,_OUT,1702,386,140,.58,t,'成品',label_y=511)
        # R works backwards from a result, U forwards from a material.
        _ring(c,project,_OUT,t,2.61,4.08,SEA)
        _ring(c,project,_RAW,t,4.13,5.66,IND)
        arrow(c,1612,360,1447,360,SEA,5,glide((t-1.84)/.89),13)
        arrow(c,1447,422,1612,422,IND,5,glide((t-3.98)/.88),13)
        _label(c,t,'R',1.73,320,37,SEA)
        _label(c,t,'U',3.88,460,37,IND)
        _label(c,t,'R  查做法，先看需要什么',1.94,602,34,SEA)
        _label(c,t,'U  查用途，看它能做什么',4.01,666,34,IND)
        _label(c,t,'这次看配方顶部的「汤锅」',5.92,770,35,INK)
        c.restore()
    if t<detail:return
    u=t-detail
    _label(c,u,'顺着配方从左往右看',.02,220,39,INK)
    _tile(c,img,_RAW,1330,408,144,.25,u,'原料',label_y=573)
    _tile(c,img,_POT,1544,407,167,1.44,u,'汤锅',label_y=573)
    _tile(c,img,_OUT,1740,408,121,2.57,u,'成品',label_y=573)
    arrow(c,1411,407,1452,407,SEA,4.8,glide((u-1.00)/.48),12)
    arrow(c,1635,407,1670,407,SEA,4.8,glide((u-2.08)/.48),12)
    for a,b,roi,col in (
        (.87,1.76,_RAW,SEA),(1.82,2.73,_POT,SEA),(2.83,3.88,_OUT,SEA),
        (4.08,5.24,(730,570,45,50),IND),(5.34,7.25,_BOWL,IND)):
        _ring(c,project,roi,u,a,b,col)
    line(c,(1250,625),(1810,625),0xFFD9E7EA,2,glide((u-2.78)/.75))
    _tile(c,img,(730,570,45,50),1324,730,74,3.66,u,'')
    _label(c,u,'水桶',3.76,731,35,IND,x=1426)
    _tile(c,img,_BOWL,1631,730,93,4.9,u,'')
    _label(c,u,'碗',5.00,731,35,IND,x=1731)

@lru_cache(maxsize=2)
def _scaled(img):
    """Output at 60% in both dimensions. Use area filtering, not an image blur."""
    # Deliberately keep it a separate raster. Cropping a source region and
    # displaying that region at another size does not change pixel count.
    import cv2
    from shore import native
    b,s,c=surface(1920,1080)
    pic(c,img,0,0,1920,1080)
    return native(cv2.resize(b,(1152,648),interpolation=cv2.INTER_AREA))


def _resolution(pl,c,fr):
    t,lower,_,_=_start(pl,c,fr,'同帧缩放 · 画质示意')
    if t<2.36:
        home=loadpic('stills/shot-06-07.png')
        gear=(1530,8,43,44)
        view=_screen(c,home,t,((.18,1.04,gear,(762,0,838,501)),))
        _ring(c,view,gear,t,.79,2.36)
    else:
        img=loadpic(pl.f.file)
        settings,percent,_=pl.f.focus
        # Actual screenshot is still 100%. Include the left triangle the
        # player uses to reduce the number. Never rewrite the filmed value.
        control=(1359,437,135,59)
        left_arrow=(1448,442,39,47)
        moves=((2.55,1.04,settings,(0,0,714,376)),
               (4.34,1.23,percent,(104,94,1539,457)),
               (5.86,1.05,(169,230,355,103),(114,83,677,406)),
               (lower-.27,1.70,control,(1047,277,553,362)),
               (14.64,1.48,control,(611,131,984,642)))
        view=_screen(c,img,t,moves)
        for roi,a,b,hue in ((settings,2.91,4.35,SEA),(percent,5.31,5.93,SEA),
                             ((169,230,355,103),6.28,8.39,SEA),
                             (control,10.1,11.93,SEA),(left_arrow,12.01,14.44,IND),
                             (control,15.89,17.96,SEA)):
            _ring(c,view,roi,t,a,b,hue)
    _sheet(c,t)
    _label(c,t,'海滨实拍  ·  放大同一盏灯',.08,205,34,INK)
    # Play the original first. Stop on one frame and compare two
    # renderings of the *same* patch. This is not a measured FPS test.
    v=pl.vid(footage('0-sea-mid'))
    freeze=3.30
    source=v(round(min(t,freeze)*v.fps))
    cur=(1242,258,576,324)
    _plate(c,source,(0,0,1920,1080),cur)
    zoom=glide((t-5.72)/1.86)
    crop=_inter((900,333,120,80),(940,360,30,20),zoom)
    on=(cur[0]+crop[0]*.3,cur[1]+crop[1]*.3,crop[2]*.3,crop[3]*.3)
    q=arrive(t,freeze,.58)
    if q<=0:return
    # Keep both comparisons visible while the lower caption explains
    # that users can undo the change. A moving split reveals the change.
    p=glide((t-freeze-.63)/.92)
    lower_t=t-lower
    s=glide((lower_t-.86)/1.21)
    x,y,w,h=on
    first=(1244,531,261,174)
    second=(1556,531,261,174)
    box(c,x-3,y-3,w+6,h+6,4,None,alpha(white,q),6,q)
    box(c,x-3,y-3,w+6,h+6,4,None,alpha(SEA,q),3,q)
    if p:
        target=_inter(on,first,p)
        line(c,(x,y+h+6),(target[0],target[1]),alpha(white,p*.83),2.8)
        line(c,(x+w,y+h+6),(target[0]+target[2],target[1]),alpha(white,p*.83),2.8)
        mat.card(c,target[0]-5,target[1]-5,target[2]+10,target[3]+10,15,white,p)
        _plate(c,source,crop,target,11,True)
    _label(c,t,'100%',4.63,744,37,SEA,x=1374,op=glide((7.63-t)/.22))
    _label(c,t,'100% · 30×20',7.63,744,32,SEA,x=1374)
    if s:
        comp=_scaled(source)
        target=_inter(on,second,s)
        line(c,(x,y+h+6),(target[0],target[1]),alpha(white,s*.8),2.8)
        line(c,(x+w,y+h+6),(target[0]+target[2],target[1]),alpha(white,s*.8),2.8)
        mat.card(c,target[0]-5,target[1]-5,target[2]+10,target[3]+10,15,white,s)
        _plate(c,comp,tuple(k*.6 for k in crop),target,11,True)
    _label(c,t,'60% · 18×12',lower+1.85,744,32,IND,x=1686)
    _label(c,t,'左边实机原值为 100%',4.96,802,30,SUB,'Medium',
           op=glide((lower+.9-t)/.42))
    _label(c,t,'宽和高各 60%，像素数约为原来的 36%',lower+1.98,802,30,INK,'Medium')


_SCENES={('06',(6,2)):_apks,('07',(8,2)):_copy,
         ('08',(9,8)):_recipe,('12B',(12,16)):_resolution}


def draw(pl,b,c,fr):
    """Dispatch only the four conceptual shots. Leave film and captions intact."""
    fn=_SCENES.get((getattr(pl.i,'episode',''),pl.k))
    if fn is None:return False
    from director import subtitle
    c.save()
    try:fn(pl,c,fr)
    finally:c.restore()
    subtitle(c,pl.i,fr,False)
    return True
