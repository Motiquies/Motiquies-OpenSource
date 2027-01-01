"""10 · Update, install and recover.  Real pixels, explanatory overlays only.

Call draw before return_guide.draw for episode 10.  The existing captions,
route anchors, video clocks and music are unchanged.  The directory is a
second recording; the paths and file moves on the margin illustrate behaviour,
not a claim that we filmed disk I/O or two sides of a failed update.
"""
from route_motion import (white, DEEP, SEA, BAY, ALERT, OCEAN, FOG,
                          soft, ss, rc, alpha, mix, line, box, dot,
                          centered, sk, stroke)
from follow_real import lens, arrival
from return_guide_reels import filename, T, VERSION
from return_guide import _stamp, _companion, CUES
from log_cards import VIEW, closed
from director import subtitle
import folio as mat
from functools import lru_cache
from pen import pic


@lru_cache(6)
def _map_frame(n):
    # One original map item from the owner's V44 master. No text, replacement
    # art or sound from that edit is carried into the tutorial.
    from reel_room import reel
    from shore import native
    import cv2 as cv
    a=reel('314').get(n)[55:385,51:381]
    return native(cv.cvtColor(a,cv.COLOR_BGR2BGRA))


def _map(c,x,y,size,t,opacity=1):
    if opacity<=.001 or size<=1:
        return
    c.save()
    rc(c,x-size/2,y-size/2,size,size,size*.12)
    pic(c,_map_frame(min(810,max(0,round(t*35)))),x-size/2,y-size/2,size,size,opacity)
    c.restore()


def _read(pl, name, sec):
    v = pl.vid(filename(name))
    return v(round(v.fps * sec))


def _cut(c, im, pose, area, r=14):
    x, y, w, h = area
    c.save()
    rc(c,x,y,w,h,r)
    m = lens(c,im,pose,area)
    c.restore()
    return m


def _pulse(t, a, b):
    return ss(t,a,.28)*(1-ss(t,b-.31,.31))


def _focus(c, r, p, color=SEA, margin=6, radius=11, width=5):
    """Opaque frame with a light halo. Never changes recorded control colours."""
    if p < .001:
        return
    x,y,w,h=r
    g=margin+3*(1-p)
    for f, stroke_width in ((alpha(DEEP,.23),width+7),(white,width+5),(color,width)):
        box(c,x-g,y-g,w+2*g,h+2*g,radius,None,alpha(f,p),stroke_width)


def _thread(c, p0, p1, q, color=SEA, opacity=1, bend=False, weight=5):
    """Path on the explanatory matte. Its endpoint is never a mouse cursor."""
    if q<=.0001 or opacity<=.001:
        return
    x,y=p0
    u,v=p1
    d=sk.Path().moveTo(x,y)
    if bend:
        d.cubicTo(x,mix(y,v,.62),u,mix(y,v,.38),u,v)
    else:
        d.cubicTo(mix(x,u,.5),y,mix(x,u,.5),v,u,v)
    stroke(c,d,alpha(white,.96*opacity),weight+7,q)
    stroke(c,d,alpha(color,opacity),weight,q)
    point=sk.PathMeasure(d,False)
    z=point.getPosTan(point.getLength()*min(1.,q))[0]
    dot(c,z.x(),z.y(),7,alpha(white,opacity),alpha(color,opacity),4)


def _tag(c,x,y,s,col,op=1,sz=33,width=420):
    centered(c,s,x,y+10*(1-op),sz,col,'Bold',width,op)


def _menu(pl,c,t,exit_hold=False):
    # PCL really says 3.5.0 here. Both recordings happen to match; never fake a
    # mismatch. Keep the entire action in the left take on its original clock.
    i=pl.i
    x,y,w,h=VIEW
    take=T[1][0]
    im=take.read(pl,t)
    cap=(x+13,y+13*9/16,w-26,h-26*9/16)
    mat.card(c,x-9,y-9,w+18,h+18,28,white,1,1.12)
    c.save()
    rc(c,x,y,w,h,20)
    m=lens(c, im, take.pose(t),cap)
    for a,b,rect,*_ in take.frames:
        if a<=t<=b:
            closed(c,m(*rect),t,a,b,SEA)
    c.restore()
    if not exit_hold:
        _stamp(c,i,'游戏实拍 · 录于 3.5.0',t)

    # The launcher excerpt is a close-up of the preceding title shot, not
    # another app drawn over the game. The original label remains fixed as
    # the other end of the connecting line finds the actual version.
    k=ss(t,8.79,.78)
    if k<1:
        c.save()
        rc(c,1359,121,560,787)
        c.translate(538*k,0)
        rise=soft(t,0,.56)
        mat.card(c,1368,137+12*(1-rise),497,737,31,white,1,1.08)
        _tag(c,1616,199,'PCL 里的名称',BAY,.74+.26*rise,40)
        u=ss(t,.55,1.88)
        launch=_read(pl,'rchoose',11.2)
        a=_cut(c,launch,(mix(1067,979,u),mix(398,396,u),mix(625,249,u)),(1391,243,450,223),16)
        _focus(c,a(907,381,105,15),_pulse(t,1.25,8.65),BAY,3.5,8,3)
        _tag(c,1616,526,'更新换的是游戏文件',DEEP,soft(t,.32,.62),37)
        _tag(c,1616,584,'启动器通常保留原名',OCEAN,soft(t,.73,.69),32)
        line(c,(1410,635),(1821,635),alpha(FOG,.72),2,ss(t,.3,.9))
        _tag(c,1616,735,'游戏里看版本',SEA,soft(t,2.26,.54),45)
        _tag(c,1616,811,'左下角第一行',DEEP,soft(t,2.48,.54),35)
        c.restore()
        # Keep the pointer in the unused area to the right of the version.
        xx, yy, ww, hh=m(*VERSION)
        _thread(c,(1430,735),(xx+ww+26,yy+hh/2),ss(t,2.43,1.04),
                SEA,_pulse(t,2.39,8.48))
    if k>0:
        c.save()
        rc(c,1359,117,560,786)
        c.translate(-543*(1-k),0)
        _companion(c,CUES[1][1],1,2,t,max(0,t-i.local[1]/60),i.durs[1]/60)
        c.restore()


# The directory in this other take is used only to locate the real entries.
# The current updater writes to .motiquies-update/stage before it replaces an
# allowed file. The example here follows a changed mod, not every file type.
def _folder(pl,c,t):
    second=t>=0
    mat.card(c,1128,137,737,737,30,white,1,1.07)
    x=1160
    y=243
    w=349
    h=593
    # Pan inside the same real directory into the next shot, no new action.
    a=ss(t,-2.99,3.59)
    screen=_read(pl,'rcupfolder',17.15)
    center=(277,mix(276,637,a),230)
    _tag(c,1497,188,'游戏目录示例',OCEAN,1,37)
    box(c,x-2,y-2,w+4,h+4,15,None,alpha(FOG,.58),2.5)
    m=_cut(c,screen,center,(x,y,w,h))
    if t<-.65:
        p=ss(t,-16.52,.55)*(1-ss(t,-3.77,.75))
        s=ss(t,-8.34,2.38)
        f=m(176,158,148,22)
        g=m(176,411,78,22)
        _focus(c,f,p,BAY)
        _focus(c,g,s*p)
        cx=1675
        ay=f[1]+f[3]/2
        by=g[1]+g[3]/2
        _thread(c,(f[0]+f[2]+13,ay),(1539,ay),ss(t,-16.25,.52),BAY,p)
        _tag(c,cx+12,ay-17,'先暂存',BAY,p,39,256)
        _tag(c,cx+12,ay+36,'等文件校验完',OCEAN,p,30,259)
        _thread(c,(cx+12,ay+76),(cx+12,by-70),s,SEA,p,bend=True,weight=6)
        _tag(c,cx+12,by-20,'退出后替换',SEA,p*soft(t,-7.50,.68),38,277)
        _tag(c,cx+12,by+36,'以更新模组为例',OCEAN,p*soft(t,-7.20,.69),30,276)
        _thread(c,(1539,by),(g[0]+g[2]+13,by),ss(t,-6.30,.53),SEA,p)
        # The owner's chest boat travels on the explanation only. It stays
        # in the margin, never over a filename or an actual clickable area.
        if p>.01:
            from reel_room import cargo
            travel=ss(t,-8.45,2.55)
            yy=mix(ay+130,by-132,travel)
            op=p*_pulse(t,-13.56,-4.15)
            if op>.001:
                pic(c,cargo(round(30+(t+13.56)*53)),cx-61,yy-53,146,106,op)
    if second or a>.1:
        for n,(rect,subtitle_) in enumerate((
            ((176,495,68,22),'单人存档'),
            ((176,600,72,22),'地图和路标'),
            ((176,747,96,22),'按键等设置'))):
            gap=.63+n*1.45
            q=ss(t,gap,.62)
            if q<.001:
                continue
            p=m(*rect)
            yy=p[1]+p[3]*.5
            _focus(c,p,q,SEA,5,9,4.8)
            _thread(c,(p[0]+p[2]+12,yy),(1545,yy),ss(t,gap+.17,.59),SEA,q)
            u=soft(t,gap+.49,.63)
            if n==1:
                _map(c,1601,yy,78*u,t,u)
                _tag(c,1748,yy,subtitle_,SEA,u,36,189)
            else:
                _tag(c,1697,yy,subtitle_,SEA,u,38,260)


def _stages(c,t):
    # These marks describe what to do next, not a second progress meter.
    coords=(218,561,909)
    a=ss(t,6.38,1.51)
    b=ss(t,12.10,1.76)
    line(c,(coords[0],759),(coords[2],759),alpha(FOG,.71),5)
    for j,p in enumerate((a,b)):
        if p>0:
            line(c,(coords[j],759),(coords[j+1],759),BAY,6,p)
    for j,(x,name) in enumerate(zip(coords,('下载并校验','正常退出','重开原实例'))):
        op=soft(t,.32+.16*j,.5)
        hot=(1-a,a*(1-b),b)[j]
        co=mat.pair(OCEAN,SEA,hot)
        dot(c,x,759,10+4*hot,white,co,4,op)
        dot(c,x,759,7,alpha(SEA,hot))
        _tag(c,x,813,name,co,op,35+3*hot,289)


def _download(pl,c,t,duration):
    # In rretry-actual the first frame with the second row of controls is
    # source frame 510 (15 fps). Hold briefly on the genuine 100% message.
    # The camera continues from the *last actual frame* of the Options view.
    # Bring in the didactic cut on a paper edge before this clip starts moving.
    enter=ss(t,0,.93)
    if enter<1:
        c.save()
        rc(c,0,115,1920*(1-enter),791)
        c.translate(-238*enter,0)
        _menu(pl,c,1087/60,True)
        c.restore()
    c.save()
    if enter<1:
        xx=1920*(1-enter)
        rc(c,xx,115,1921-xx,791)
        c.translate(194*(1-enter),0)
    sec=arrival(((0,29.3333),(.9333,29.3333),(5.6,34.0),(8.7,34.7),(13.2,36.8),(18,37.8)),t,False)[0]
    up=_read(pl,'rretry-actual',sec)
    mat.card(c,54,137,1028,737,30,white,1,1.07)
    z=ss(t,12.58,1.18)
    _tag(c,567,188,'更新器实拍',BAY,1-ss(t,12.5,.45),37)
    _tag(c,567,188,'重开位置 · PCL 示例',BAY,soft(t,13.04,.52),37)
    c.save()
    rc(c,74,226,988,500,18)
    if z<1:
        c.save()
        c.translate(-1027*z,0)
        m=_cut(c,up,(960,535,1107),(74,226,988,500))
        for a,b,rect,tone in (
            (1.10,5.43,(467,405,984,117),BAY),
            (5.65,8.76,(777,403,366,47),ALERT),
            (8.87,12.47,(585,662,364,62),SEA)):
            _focus(c,m(*rect),_pulse(t,a,b),tone,6,8,5)
        c.restore()
    if z>0:
        c.save()
        c.translate(1027*(1-z),0)
        im=_read(pl,'rplayer',19.14)
        m=_cut(c,im,(682,697,mix(519,379,ss(t,13.67,1.72))),(74,226,988,500))
        _focus(c,m(547,658,259,53),_pulse(t,13.86,18),BAY)
        c.restore()
    c.restore()
    _stages(c,t)
    _folder(pl,c,t-duration)
    c.restore()
    if 0<enter<1:
        line(c,(xx,132),(xx,884),alpha(white,.99),15)
        line(c,(xx,139),(xx,876),alpha(SEA,.83),5)


def _failure(pl,c,t):
    # A network error and a separate example of a new installation. The
    # directory on the right never disappears when the top branch fails.
    warn=_read(pl,'rretry-actual',min(3.37,1.5+t*.13))
    s=ss(t,7.52,1.33)
    a=ss(t,0,.86)
    mat.card(c,54,137,1028,737-392*s,30,white,1,1.06)
    _tag(c,567,188,'重开位置 · PCL 示例',BAY,1-ss(t,0,.33),37)
    _tag(c,565,188,'另一种情况 · 下载中断',ALERT,soft(t,.34,.46)*(1-ss(t,7.49,.44)),37)
    _tag(c,565,188,'10A   原实例回退或更新失败',ALERT,soft(t,8.06,.61),37,885)
    c.save()
    rc(c,74,226,988,500-269*s,18)
    if a<1:
        c.save()
        c.translate(-1027*a,0)
        im=_read(pl,'rplayer',19.14)
        m=_cut(c,im,(682,697,379),(74,226,988,500))
        _focus(c,m(547,658,259,53),1-a,BAY)
        c.restore()
    c.save()
    c.translate(1027*(1-a),0)
    m=_cut(c,warn,(960,mix(535,387,s),mix(1107,806,s)),(74,226,988,500-269*s))
    _focus(c,m(848,290,226,56),_pulse(t,1.12,3.12),ALERT)
    _focus(c,m(713,580,496,46),_pulse(t,3.38,7.03),SEA)
    _focus(c,m(734,403,451,50),_pulse(t,8.86,12.86),ALERT)
    c.restore()
    c.restore()
    if a<1:
        c.save()
        rc(c,67,730,1000,118)
        c.translate(0,130*a)
        _stages(c,17.72)
        c.restore()
    _tag(c,565,803,'先保留原来的游戏',SEA,_pulse(t,.87,7.52),44,803)
    reveal=ss(t,8.47,.92)
    if reveal>.001:
        y=510+33*(1-reveal)
        mat.card(c,54,y,1028,364,30,white,reveal,1.06)
        _tag(c,565,y+58,'10B   另装新版后，导入旧资料',BAY,soft(t,8.56,.62),37,885)
        c.save()
        rc(c,74,y+103,988,231,16)
        c.translate(0,(1-reveal)*242)
        # This is a signpost to episode 10B. Stop *before* the click: the
        # uninterrupted action on the source clock belongs in that episode.
        sec=arrival(((8.83,5.31),(11.53,6.2),(15.73,6.77)),t,False)[0]
        im=_read(pl,'rimport01',sec)
        zoom=ss(t,9.11,2.27)
        pos=(mix(800,636,zoom),mix(995,1027,zoom),mix(871,340,zoom))
        mm=_cut(c,im,pos,(74,y+103,988,231))
        _focus(c,mm(494,995,304,62),_pulse(t,10.93,15.53),BAY)
        c.restore()
    _folder(pl,c,t)


def _bridge(pl,c,t):
    # Actual updater excerpts, with a pointer from the version line to its
    # meaning. The second cut is a comparison of captures, not a live replay.
    ready=_read(pl,'rlive-rise01',14.1)
    a=ss(t,8.21,1.42)
    b=ss(t,17.19,1.58)
    y=154+49*b
    h=374-99*b
    mat.card(c,54,137,1811,737,32,white,1,1.14)
    q=ss(t,.46,1.59)
    width=mix(1266,700,q)+146*a-166*b
    v=mix(mix(399,379,q),547,a)-198*b
    m=_cut(c,ready,(960,v,width),(78,y,1763,h),20)
    left=m(752,360,222,36)
    right=m(1023,360,149,36)
    for rect,start,end,tone in (
        (left,.74,4.72,BAY),(right,4.79,8.22,SEA),
        (m(728,535,208,39),9.75,13.39,BAY),
        (m(944,535,250,39),13.42,17.2,SEA),
        (right,18.91,25.3,SEA)):
        _focus(c,rect,_pulse(t,start,end),tone,8,14,6)
    if a<1:
        for j,(r,word,sub,tone,x,st) in enumerate((
             (left,'现在','游戏还在过渡版',BAY,491,1.35),
             (right,'本轮目标','退出后才会安装',SEA,1414,4.29))):
            op=soft(t,st,.61)*(1-ss(t,8.22,.55))
            outer=(r[2]-14) if j else 14
            _thread(c,(r[0]+outer,r[1]+r[3]+20),(x,603),ss(t,st,.79),tone,op,True)
            _tag(c,x,684,word,tone,op,57,620)
            _tag(c,x,773,sub,DEEP,op,42,687)
    if a>0 and b<1:
        op=1-ss(t,17.1,.72)
        for name,im,cam,x,st,color in (
            ('先等「正常退出游戏」出现',ready,(768,693,396),494,8.96,BAY),
            ('再打开同一份游戏',_read(pl,'rplayer',19.14),(676,684,338),1424,12.59,SEA)):
            s=soft(t,st,.8)*op
            if s<.002:
                continue
            yy=666+58*(1-s)
            _tag(c,x,601,name,color,s,36,723)
            c.save()
            rc(c,x-339,yy,678*s,132,18)
            _cut(c,im,cam,(x-339,yy,678,132),18)
            c.restore()
        _thread(c,(849,735),(1062,735),ss(t,11.84,1.09),SEA,op)
    if b>0:
        u=soft(t,17.8,.87)
        g=_read(pl,'rlive-confirm01',1.63)
        area=(176,639+35*(1-u),725,124)
        c.save()
        rc(c,176,604,725*u,200,18)
        mm=_cut(c,g,(115,967,230),area,18)
        card=mm(5,955,183,27)
        _focus(c,card,_pulse(t,18.78,25.28),SEA,5,10,5)
        c.restore()
        # Trace the target to the actual version without crossing the small
        # status line below the target. Only the matte carries the long line.
        op=_pulse(t,19.24,25.38)
        if op>.001:
            a1=right[0]+right[2]-12
            a2=right[1]+right[3]+22
            path=sk.Path().moveTo(a1,a2)
            path.cubicTo(a1,581,a1,553,a1-117,553)
            path.lineTo(731,553)
            path.cubicTo(661,553,625,551,625,632)
            phase=ss(t,19.22,1.29)
            stroke(c,path,alpha(white,op),12,phase)
            stroke(c,path,alpha(SEA,op),5,phase)
            if phase>.999:
                dot(c,625,632,7,white,alpha(SEA,op),4)
        _tag(c,1348,624,'重开后看主菜单左下角',SEA,u,44,814)
        _tag(c,1348,707,'确认和官网一致再进服',DEEP,soft(t,18.7,.75),40,808)
        _tag(c,1348,803,'总在同一步打转？看 10A',ALERT,soft(t,22.09,.66),37,850)


def _visit(c,t):
    """B-roll, never a substitute for a login, update or version screen.

    Three separately labelled location shots from the player's own archive.
    A soft wipe runs on the images, not on text or operating instructions.
    """
    from reel_room import widescreen,reel
    x,y,w,h=VIEW
    mat.card(c,x-9,y-9,w+18,h+18,28,white,1,1.12)
    c.save()
    rc(c,x,y,w,h,20)
    shots=(('0-sea-mid',0,9.6),('1120-sea-walk',8.81,13.96),('shore-garden',13.17,18.1))
    for n,(label,start,stop) in enumerate(shots):
        if t<start or t>stop:
            continue
        amount=ss(t,start,.77) if n else 1.
        if amount<.0001:
            continue
        ratio=(t-start)/(stop-start)
        pos=(reel(label).count-1)*ratio
        c.save()
        rc(c,x+w*(1-amount),y,w*amount,h)
        pic(c,widescreen(label,round(pos)),x,y,w,h)
        if amount<1.:
            line(c,(x+w*(1-amount),y),(x+w*(1-amount),y+h),white,9)
        c.restore()
    c.restore()
    mid=1616
    mat.card(c,1368,137,497,737,31,white,1,1.07)
    q=ss(t,8.75,.69)
    _tag(c,mid,213,'更新后回到海滨',DEEP,soft(t,0,.51),43)
    _map(c,mid,382,184+18*soft(t,.28,.94),t,soft(t,.16,.55))
    line(c,(1412,522),(1820,522),alpha(FOG,.61),3,ss(t,.3,.8))
    c.save()
    rc(c,1380,533,475,313)
    for j,(head,tip,details) in enumerate((
            ('已经绑定过','用原玩家名直接进服','试按键，看看路标和收藏'),
            ('全部正常就完成了','旧游戏目录先留着','多下的安装包怎么清？看 10C'))):
        c.save()
        c.translate(486*(j-q),0)
        a=0 if not j else 9
        _tag(c,mid,603,head,SEA,soft(t,a,.62),42,436)
        _tag(c,mid,699,tip,DEEP,soft(t,a+.47,.73),38,443)
        _tag(c,mid,790,details,BAY,soft(t,a+2.69,.65),32,446)
        c.restore()
    c.restore()


def draw(pl,b,c,fr):
    i=pl.i
    if getattr(i,'episode','')!='10' or i.ch!=11 or i.index not in (1,2,3,28,29):
        return False
    t=fr/60
    c.clear(white)
    c.save()
    try:
        mat.bed(c,i.ch,t+2.0)
        if i.index==1:
            _menu(pl,c,t)
        else:
            if i.index==2:
                _download(pl,c,t,i.frames/60)
                label='旧版实拍 · 更新流程示意'
            elif i.index==3:
                _failure(pl,c,t)
                label='断网示例 · 另附目录实拍'
            elif i.index==29:
                _visit(c,t)
                label='海滨实拍 · 进服后示意'
            else:
                _bridge(pl,c,t)
                label='旧版升级示例 · 实拍局部'
            _stamp(c,i,label,t)
    finally:
        c.restore()
    subtitle(c,i,fr,False)
    return True
