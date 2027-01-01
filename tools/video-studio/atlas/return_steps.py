"""Recorded evidence and explanatory inserts for 10A / 10B / 10C.

The left recording uses return_guide_reels unmodified (including the original
frame clock, camera, crop, outlines and provenance stamp). Everything added
here lives on the facing page. The inset for 10C is a separate, named walking
test, not evidence that a particular player's migration has succeeded.
"""
from functools import lru_cache
import folio as mat
from route_motion import (soft,ss,rc,alpha,mix,white,DEEP,BAY,SEA,ALERT,
                          OCEAN,FOG,line)
from cinema import where
from director import subtitle
from review_motion import progress
from return_explain import _cut,_focus,_pulse,_tag,_map,_read
from return_guide import _stamp
from return_guide_reels import T,choose,filename
from log_cards import VIEW,closed
from follow_real import lens

MID=1616
TIMELINE={'10A':31,'10B':25,'10C':33}


def _paper(c,t):
    """Match the original page's footprint, including shadows below it."""
    mat.card(c,1368,137+11*(1-soft(t,0,.55)),497,422,31,white,1,1.05)
    mat.card(c,1368,590+17*(1-soft(t,.05,.6)),497,284,30,white,1,1)


def _foot(c,age,title,s1,s2,tone=BAY):
    _tag(c,MID,655,title,tone,.78+.22*soft(age,0,.48),39,433)
    _tag(c,MID,729,s1,DEEP,.68+.32*soft(age,.10,.56),34,439)
    _tag(c,MID,787,s2,OCEAN,.67+.33*soft(age,.35,.67),32,439)


def _strip(c,j,total,age):
    w=(397-(total-1)*10)/total
    for k in range(total):
        show=1 if k<j else ss(age,0,.58) if j==k else 0
        progress(c,1417+k*(w+10),826,w,show,BAY,1,8)


def _filename(c,img,rect,area,t,a,z,tone):
    x,y,w,h=rect
    m=_cut(c,img,(x+w/2,y+h/2,max(w+6,(h+1)*area[2]/area[3])),area,9)
    _focus(c,m(x,y,w,h),_pulse(t,a,z),tone,3,7,4)


def _interrupted(c,img,t,j,age):
    # No footage of a rollback exists here. Name exactly what was captured:
    # a separate directory, then the older client's network failure screen.
    _paper(c,t)
    if j==0:
        _tag(c,MID,203,'提示「已回退」时',ALERT,1,42)
        _tag(c,MID,274,'更新器已恢复先前文件',DEEP,soft(t,.21,.7),34)
        _filename(c,img,(178,159,127,19),(1422,327,390,60),t,.95,9.6,ALERT)
        _tag(c,MID,445,'保留这个更新目录',BAY,soft(t,.57,.64),37)
        _tag(c,MID,515,'里面有这次失败的记录',OCEAN,soft(t,.85,.62),32)
        _map(c,1461,703,108,t,soft(t,.35,.74))
        _tag(c,1682,674,'原来的游戏也保留',SEA,.8+.2*soft(t,.11,.6),34,310)
        _tag(c,1682,741,'地图和设置还要用',DEEP,soft(t,.57,.5),30,309)
        _tag(c,MID,798,'先记下时间和完整提示',OCEAN,soft(t,1.26,.58),29)
    elif j==1:
        _tag(c,MID,203,'实拍是网络中断',ALERT,1,42)
        _tag(c,MID,273,'这里没有提示回退',DEEP,.9+.1*soft(age,0,.45),33)
        # Both pieces of text come from the same contemporaneous frame.
        m=_cut(c,img,(840,429,196),(1420,326,392,79),10)
        _focus(c,m(745,417,192,25),_pulse(t,10.44,13.66),BAY,5,8,4)
        _tag(c,MID,458,'先恢复网络，再点「重试」',SEA,soft(age,.45,.61),33)
        _tag(c,MID,516,'左边是旧版的按钮名称',OCEAN,soft(age,.63,.66),30)
        _foot(c,age,'重新尝试自动更新','失败后才会出现这个选项','也可以在主菜单或选项里找')
    else:
        _tag(c,MID,201,'仍然失败，先停下',ALERT,1,40)
        _tag(c,MID,274,'保留这份更新记录',DEEP,soft(age,0,.52),34)
        m=_cut(c,img,(960,556,380),(1390,319,452,68),11)
        for start,end,r,tone in ((20.87,22.88,(790,543,211,28),BAY),
                                  (23,25.39,(1010,543,123,28),SEA)):
            _focus(c,m(*r),_pulse(t,start,end),tone,4,8,4)
        _tag(c,MID,447,'先遮住账号和私人路径',OCEAN,soft(age,.45,.67),33)
        _tag(c,MID,514,'看第 13 集反馈',SEA,soft(age,.76,.62),40)
        _foot(c,age,'已经另装了新版？','别删旧游戏，资料还在里面','跟着 10B 导入自己的资料')
    _strip(c,j,3,age)


@lru_cache(1)
def _still_pair():
    # The live preview disappears on confirmation. Keep a still of the exact
    # two lines on the right, without pausing/seeking the actual take at left.
    import cv2 as cv
    from shore import native
    v=cv.VideoCapture(str(filename('rimport01')),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    try:
        v.set(cv.CAP_PROP_POS_FRAMES,round(v.get(cv.CAP_PROP_FPS)*29.9))
        ok,a=v.read()
        if not ok or a.shape[:2]!=(1080,1920):
            raise ValueError('Missing waypoint preview from rimport01')
        return native(cv.cvtColor(a[140:260,700:980],cv.COLOR_BGR2BGRA))
    finally:
        v.release()


def _pair(c,t,age,j):
    # The two original lines appear after the list loads. At no point draw
    # reconstructed coordinates or synthetic preview rows over the game.
    _paper(c,t)
    shrink=ss(t,.55,1.61)
    _map(c,mix(MID,1448,shrink),mix(355,210,shrink),mix(234,83,shrink),t)
    _tag(c,1676,205,'都叫「海滨车站」',DEEP,soft(t,1.52,.61),36,334)
    for title,label_y,src,hit,start,tone in (
            ('新游戏已经有的',296,(890,166,157),(817,153,46,25),2.46,BAY),
            ('旧游戏带过来的',442,(803,232,157),(730,219,46,25),6.69,SEA)):
        u=soft(t,start,.63)
        if u<.001:
            continue
        _tag(c,MID,label_y,title,tone,u,31,391)
        c.save()
        rc(c,1417,label_y+22,396*ss(t,start+.06,.51),89,10)
        m=_cut(c,_still_pair(),(src[0]-700,src[1]-140,src[2]),(1428,label_y+28,375,75),10)
        c.restore()
        _focus(c,m(hit[0]-700,hit[1]-140,hit[2],hit[3]),ss(t,start+1.01,.54),tone,4,10,4)
    if j==0:
        _foot(c,age,'先看第一组数字','它标出东西方向的位置','名字相同，地点也可能不同')
    else:
        _foot(c,age,'两地相距 20 格','这两条路标都留着','选错来源就先返回修改',SEA)
    _strip(c,j,4,age)


def _check(pl,c,img,t,j,age):
    _paper(c,t)
    if j==0:
        _tag(c,MID,192,'这些都要留着',ALERT,1,41)
        for source,word,st,en,k in (
                ((178,496,55,18),'单人存档',2.23,4.11,0),
                ((178,601,56,18),'地图和路标',4.42,6.28,1),
                ((178,748,81,18),'按键等设置',6.84,9.92,2)):
            y=285+103*k
            q=soft(t,.22+.35*k,.55)
            if q>.002:
                c.save()
                rc(c,1388,y-43,461*q,83)
                _filename(c,img,source,(1398,y-29,202,58),t,st,en,BAY)
                _tag(c,1735,y,word,SEA if st<t<en else DEEP,q,32,198)
                c.restore()
            if k<2:
                line(c,(1400,y+51),(1832,y+51),alpha(FOG,.69),2,ss(t,.12+.28*k,.54))
        _foot(c,age,'看到文件只是第一步','重新打开要保留的那份游戏','亲自试过，再清理多余下载')
    else:
        _tag(c,MID,189,'另段实拍 · 试着走几步',BAY,1,33,433)
        # Keep this insert in the first ten seconds of our isolated test.
        # No chat, telemetry dialog, log, server address or account name.
        other=_read(pl,'rlessonWalk',min(age,10.48))
        z=ss(age,1.37,2.18)*(1-ss(age,6.36,1.89))
        a=_cut(c,other,(mix(960,1736,z),mix(540,179,z),mix(1919,500,z)),(1391,233,451,305),17)
        _focus(c,a(1733,290,89,31),_pulse(age,3.83,6.26),SEA,4,8,4)
        _foot(c,age,'资料少了就先停下','再查路标、收藏和单人存档','缺资料看 10B，别删原游戏',ALERT)
    _strip(c,j,2,age)


def draw(pl,b,c,fr):
    i=pl.i
    if i.ch!=11 or TIMELINE.get(getattr(i,'episode',''))!=i.index:
        return False
    t=fr/60
    j,age,_=where(i,fr)
    # Once the confirmation dialog closes, return to the step-by-step
    # captions for 10B. The existing camera, UI and results stay unaltered.
    if i.index==25 and j>=2:
        return False
    track=choose(T[i.index],t)
    img=track.read(pl,t)
    x,y,w,h=VIEW
    c.clear(white)
    c.save()
    try:
        mat.bed(c,i.ch,t+2.)
        mat.card(c,x-9,y-9,w+18,h+18,28,white,1,1.12)
        c.save()
        try:
            screen=VIEW
            if track.name=='rimport01':
                screen=(x+13,y+13*9/16,w-26,h-26*9/16)
            rc(c,x,y,w,h,20)
            remap=lens(c,img,track.pose(t),screen,track.crop)
            for a,z,rect,*tone in track.frames:
                if track.name=='rminekeys' and a==11:
                    # Source frame 330 has already replaced the button with
                    # search suggestions. Finish its outline on frame 329.
                    z=12.2
                if a<=t<=z:
                    closed(c,remap(*rect),t,a,z,tone[0] if tone else SEA)
        finally:
            c.restore()
        _stamp(c,i,track.label,t)
        if i.index==31:
            _interrupted(c,img,t,j,age)
        elif i.index==25:
            _pair(c,t,age,j)
        else:
            _check(pl,c,img,t,j,age)
    finally:
        c.restore()
    subtitle(c,i,fr,False)
    return True
