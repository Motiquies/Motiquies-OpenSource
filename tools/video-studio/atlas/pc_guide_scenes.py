"""Film-backed visual explanations for the desktop route.

A focus mark is always a rectangle in *source pixels*. The same transform
is used for the screen recording and the border. All captions live outside
the footage. No desktop, cursor or launcher UI is drawn synthetically.
"""
from functools import lru_cache

from cinema import atom, where, inside
from choreography import arrive, glide
from follow_real import lens
from pen import alpha, box, dot, line, loadpic, sk, white
from review_motion import (
    JADE, OCEAN, WARM, PLUM, DEEP, TEXT, blend, write, label, paper, layer,
    end, progress, mat, slide_title,
)

# 16:9. Keep the actual full desktop in view until a zoom starts.
LEFT = (67, 156, 1200, 675)
BASE = (960, 540, 1920)


def zoom(a, b, p):
    return tuple(x + (y-x)*p for x,y in zip(a,b))


def move(t, *frames):
    """Nonlinear keyframes. Adjacent equal values deliberately hold the lens."""
    if t <= frames[0][0]:
        return frames[0][1]
    for (start, eye), (stop, target) in zip(frames,frames[1:]):
        if t <= stop:
            return zoom(eye, target, glide((t-start)/(stop-start)))
    return frames[-1][1]


@lru_cache(maxsize=4)
def picture(name):
    return loadpic(name)


def scene(pl, name, sec):
    if name.endswith('.png'):
        return picture(name)
    video = pl.vid(name)
    return video(round(max(0,sec)*video.fps))


def take(pl, c, name, sec, camera, slot=LEFT, paper_color=white):
    x,y,w,h = slot
    paper(c,x-10,y-10,w+20,h+20,1,paper_color,28)
    img = scene(pl, name, sec)
    c.save()
    try:
        c.clipRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(*slot),18,18),True)
        return lens(c,img,camera,slot)
    finally:
        c.restore()


def focus(c, remap, rect, t, begin, stop, color=JADE, slot=LEFT):
    if t<=begin or t>=stop:
        return
    mapped=remap(*rect)
    if inside(mapped,slot):
        q=arrive(t,begin,.28)*(1-blend(t,stop-.20,.20))
        atom(c,*mapped,t-begin,q,color)


def steps(c,t,i,rows,tone=JADE,selected=None):
    """The complete stack stays visible. Only its current destination changes."""
    n=len(rows)
    top=149
    gap=17
    h=(686-(n-1)*gap)/n
    for no, (time,heading,note) in enumerate(rows):
        q=arrive(t,no*.095,.53)
        if q < .003:continue
        a=blend(t,time,.40)
        if no<n-1:a*=1-blend(t,rows[no+1][0],.4)
        if selected is not None:
            a=float(selected==no)*q
        done=blend(t,time,.42)
        y=top+no*(h+gap)
        layer(c,1306-7*a,y,q,23,.985)
        wid=551+7*a
        paper(c,0,0,wid,h,q,white,24)
        if a>.003:
            box(c,0,0,wid,h,24,None,alpha(tone,q*a),4.8)
        center=h/2
        circle=mat.pair(tone,white,.88)
        dot(c,62,center,33+3*done,alpha(mat.pair(circle,tone,done),q))
        write(c,str(no+1).zfill(2),62,center+11,29,
              mat.pair(tone,white,done),'Bold',55,q,'c')
        tx=arrive(t,.09+no*.095,.48)
        write(c,heading,121,center-8+(1-tx)*14,39,mat.pair(DEEP,tone,a),'Bold',410,tx)
        write(c,note,121,center+42+(1-tx)*11,30,TEXT,'Medium',406,tx)
        end(c)


def resolve(i):
    key=(i.ch,i.index)
    if i.episode=='01':
        return BASICS.get(key)
    if i.episode in ('02','02B') and key==(4,8):
        return installation
    if i.episode in ('03','04') and key==(5,1):
        return standard
    if i.episode in ('03','04') and key==(5,22):
        return verify
    if i.episode=='04' and key==(5,10):
        return hmcl
    return None


def launcher(pl,c,fr):
    i=pl.i
    t=fr/60
    # Retain both complete button animations. The takes meet on the same
    # fully populated version list, never on a spinner or a blank pane.
    _,choice,select,game,_=[v/60 for v in i.local]
    slide_title(c,i,t,'旧包实拍')
    overview=(957,520,1030)
    button=(731,657,697)
    if t<select:
        sec=t*.64 if t<=choice else .64*choice+t-choice
        # The first second establishes the entire desktop and taskbar.
        cam=move(t,(.68,BASE),(2.0,overview),(3.75,overview),
                 (choice+.25,button),(choice+.95,button),
                 (choice+1.84,overview),(choice+2.2,overview),
                 (choice+3.49,(1044,425,704)))
        point=take(pl,c,'reels/rchoose.mp4',sec,cam)
        focus(c,point,(527,261,865,516),t,.6,3.65)
        focus(c,point,(545,722,128,37),t,choice-.41,choice+1.23)
        focus(c,point,(861,371,256,53),t,choice+2.10,select)
    elif t<game+.88:
        a=t-select
        sec=min(a,5.58)
        cam=move(a,(2.98,(1044,425,704)),(4.09,overview),
                 (4.58,overview),(5.63,button))
        point=take(pl,c,'reels/rplayer.mp4',sec,cam)
        focus(c,point,(861,371,256,53),a,.08,4.33)
        focus(c,point,(546,654,270,65),a,5.10,game+.88-select)
    else:
        a=t-game-.88
        point=take(pl,c,'surround/neo4.png',0,
                   move(a,(.38,BASE),(1.39,(956,520,1070)),(2.38,(956,520,1070)),(3.68,(755,609,782))))
        focus(c,point,(535,695,174,26),a,2.4,i.frames/60-game-.88)
    steps(c,t,i,(
        (0,'打开启动器','这里用 PCL 来演示'),
        (choice,'找到版本选择','一行代表一份游戏'),
        (select,'选中想玩的实例','名字会出现在按钮下方'),
        (game,'启动后看主菜单','游戏会另开一个窗口'),
    ))


def folder(pl,c,fr):
    """Follow two launcher controls, then open out the contents of a real example directory."""
    from pen import pic
    from choreography import group
    i=pl.i
    t=fr/60
    slide_title(c,i,t,'PCL 实拍 · 旧实例' if t<6.30 else '另一份游戏目录示例')
    overview=(956,521,1112)
    right=1578
    if t<6.30:
        cam=move(t,(.06,overview),(.99,(747,632,666)),(1.94,(747,632,666)),
                 (2.94,overview),(3.37,overview),(4.55,(894,574,619)))
        image=scene(pl,'reels/rplayer.mp4',20.80+t)
        point=take(pl,c,'reels/rplayer.mp4',20.80+t,cam)
        focus(c,point,(678,720,139,39),t,.22,2.28)
        focus(c,point,(715,640,142,39),t,3.50,6.29)
        # The enlargements use the very same pixels as the left-hand take.
        # Once PCL changes views the previous crop is no longer drawn.
        op=arrive(t,.02,.43)*(1-blend(t,6.05,.25))
        group(c,op,42,21,anchor=(right,480),scale=.025)
        paper(c,1306,149,551,686,1,white,29)
        label(c,'先认准这一份游戏',right,221,437,OCEAN,1,34)
        write(c,'实例',right,335,52,DEEP,'Bold',470,1,'c')
        write(c,'启动器里装好的一份游戏',right,403,33,TEXT,'Medium',505,1,'c')
        line(c,(right-212,459),(right+212,459),0xFFDAE6ED,3)
        for begin,stop,lab,small,rc in (
              (.53,2.4,'先点「版本设置」','在启动按钮下方',(679,719,132,41)),
              (3.46,6.26,'再点「版本文件夹」','打开这份游戏所在的目录',(713,640,146,40))):
            a=arrive(t,begin-.30,.30)*(1-blend(t,stop-.16,.16))
            if a<=.002:continue
            write(c,lab,right,553,40,JADE,'Bold',501,a,'c')
            write(c,small,right,769,32,TEXT,'Medium',515,a,'c')
            pos=point(*rc)
            q=blend(t,begin,.61)
            w=385
            x,y,rw,rh=zoom(pos,(right-w/2,598,w,rc[3]*w/rc[2]),q)
            y-=58*4*q*(1-q)
            if q>0:
                box(c,x-6,y-6,rw+12,rh+12,14,alpha(white,q*a),alpha(OCEAN,q*a),4)
                pic(c,image,x,y,rw,rh,a*q,src=rc)
        c.restore()
    else:
        # Different installation shown on purpose. Never imply the user saw PCL click
        # into this HMCL folder. Every highlighted entry is cut from the same take.
        a=t-6.30
        image=scene(pl,'reels/rclogsall.mp4',27.22+a)
        point=take(pl,c,'reels/rclogsall.mp4',27.22+a,
                   move(a,(0,(598,334,1196)),(.92,(464,254,898)),(1.28,(464,254,898)),(2.48,(427,348,831))))
        focus(c,point,(461,53,110,25),a,.04,1.01)
        focus(c,point,(174,180,95,23),a,.65,1.41,OCEAN)
        focus(c,point,(174,390,95,23),a,1.23,2.08,OCEAN)
        focus(c,point,(174,495,95,23),a,1.86,3.28,JADE)
        come=arrive(a,0,.29)
        group(c,come,0,26,anchor=(right,490),scale=.018)
        paper(c,1306,149,551,686,1,white,28)
        write(c,'这个文件夹里有什么？',right,235,39,DEEP,'Bold',508,1,'c')
        trunk=1349
        line(c,(trunk,303),(trunk,668),0xffb6d2d6,6,blend(a,.26,1.58))
        for n,(at,labeltext,rc) in enumerate((
                (.18,'部分设置',(177,181,64,21)),
                (.72,'游戏日志',(177,391,58,21)),
                (1.26,'单人存档',(177,496,65,21)))):
            q=blend(a,at,.63)
            if q<.001:continue
            y=349+159*n
            line(c,(trunk,y),(trunk+44,y),0xffb6d2d6,5,q)
            hue=JADE if n==2 else OCEAN
            dot(c,trunk,y,9,alpha(hue,q))
            box(c,1380,y-62,451,124,20,alpha(mat.pair(hue,white,.92),q))
            show=arrive(a,at+.34,.38)
            write(c,labeltext,1594+16*(1-show),y+12,34,DEEP,'Bold',216,show)
            size=2.54
            x,yy,w,h=zoom(point(*rc),(1401,y-rc[3]*size/2,rc[2]*size,rc[3]*size),q)
            yy-=62*4*q*(1-q)
            box(c,x-4,yy-4,w+8,h+8,8,alpha(white,q),alpha(hue,q*(1.-q)),3)
            pic(c,image,x,yy,w,h,q,src=rc)
        c.restore()


def automatic(pl,c,fr):
    i=pl.i
    t=fr/60
    split=i.local[1]/60
    slide_title(c,i,t,'PCL 实拍')
    if t<split:
        # One continuous scroll from instance overview into its settings.
        cam=move(t,(.05,(968,520,1110)),(1.36,(806,511,836)),
                 (1.6,(806,511,836)),(3.1,(945,540,955)),
                 (4,(945,540,955)),(5.45,(897,610,632)))
        point=take(pl,c,'reels/rplayer.mp4',26.20+t,cam)
        focus(c,point,(526,351,133,38),t,.16,1.57)
        focus(c,point,(701,641,151,75),t,3.67,5.93)
    else:
        # Real selected radio button on a separate global-settings capture.
        a=t-split
        point=take(pl,c,'surround/memory.png',0,
                   move(a,(0,(958,525,1200)),(1.81,(934,466,656)),(2.49,(934,466,656)),(4.4,(854,481,535))))
        focus(c,point,(694,421,111,33),a,.58,4.66)
    steps(c,t,i,(
        (0,'当前实例的设置','只管这一份游戏'),
        (2.9,'跟随全局设置','沿用启动器的选择'),
        (split,'全局设置示例','蓝点选中「自动配置」'),
    ),OCEAN)


def manual(pl,c,fr):
    i=pl.i
    t=fr/60
    slide_title(c,i,t,'分配示意')
    split=i.local[1]/60
    switch=blend(t,split,.92)
    # Each block is a GiB. The two examples interpolate by size, while
    # labels change at the cue boundary rather than invent interim readings.
    for k,(physical,assigned,name,note,col) in enumerate((
        (8,4,'独立显卡 · 先试低画质','核显会共用内存，建议整机 12 GB 起',JADE),
        (16,6,'留出系统和其他程序的空间','游戏还有其他开销，别把整机内存全分完',OCEAN))):
        y=151+346*k
        q=arrive(t,.13*k,.51)
        if q<.002:continue
        strength=(1-switch) if k==0 else switch
        layer(c,66,y,q,23)
        paper(c,0,0,1788,320,q,white,29)
        box(c,0,0,1788,320,29,None,alpha(col,strength*q),5)
        label(c,'整机 '+str(physical)+' GB',202,81,286,col,q,36)
        write(c,name,381,94,39,DEEP,'Bold',833,q)
        barw=(1680-15*10)/16
        fill=blend(t,.28 if k==0 else split+.16,1.27)
        for n in range(physical):
            b=arrive(t,.3+k*.12+n*.042,.52)
            if b<.004:continue
            x=54+n*(barw+10)
            box(c,x,147+(1-b)*20,barw,65,13,alpha(mat.pair(col,white,.815),b*q))
            a=blend(fill*assigned,n,.99) if n<assigned else 0
            if a>.001:box(c,x,147+(1-b)*20,barw,65,13,alpha(col,q*a*b))
        detail=arrive(t,.78 if k==0 else split+.69,.65)
        write(c,'给游戏 '+str(assigned*1024)+' MB',1725,96+(1-detail)*12,43,
              col,'Bold',470,q*detail,'r')
        write(c,note,54,275,36,TEXT,'Medium',1270,q)
        write(c,'每格约 1 GB',1723,275,31,col,'Medium',380,q,'r')
        end(c)


def comparison(pl,c,fr):
    """Two real downloads become two install paths. Rejoin on the main menu."""
    i=pl.i
    j,a,d=where(i,fr)
    t=fr/60
    _,switch,join,finish=[p/60 for p in i.local]
    slide_title(c,i,t,'只选一种')
    if j==2:
        # The title screen is a separate real capture, not a simulated result.
        p=take(pl,c,'surround/neo4.png',0,move(a,
            (0,BASE),(1.7,(963,521,1072)),(3.5,(963,521,1072)),
            (4.8,(722,614,659)),(6.0,(722,614,659)),(7.3,(963,521,1072))))
        focus(c,p,(533,693,182,29),a,3.2,6.7)
        focus(c,p,(603,502,180,41),a,7.55,finish-join-.03)
        steps(c,a,i,(
            (0,'安装时保持联网','启动器会继续补齐文件'),
            (3.2,'核对整合包版本','看游戏主菜单左下角'),
            (7.2,'已经装好就看 07','选线路，绑定并登录'),
        ))
        return
    for k in range(2):
        x=66+912*k
        q=arrive(t,.07+k*.11,.71)
        u=blend(t,switch-.05,.63)
        active=u if k else 1-u
        if q<.002:continue
        color=OCEAN if k else JADE
        layer(c,x,157-11*active,q,47)
        paper(c,0,0,875,675,q,white,29)
        box(c,0,0,875,675,29,None,alpha(color,active*q),5)
        label(c,'03 / 04' if k else '02',112,69,138,color,q,31)
        write(c,'标准 ZIP' if k else 'Windows PCL2 便携版',209,86,47,
              DEEP,'Bold',620,q)
        slot=(35,126,805,356)
        c.save()
        c.clipRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(*slot),19,19),True)
        local=t-switch if k else t
        if k and local>2.9:
            # The actual HMCL local-import recording reaches the ZIP picker.
            sec=min(25.6,20.0+local-2.90)
            p=lens(c,scene(pl,'reels/rchmcomplete.mp4',sec),
                   move(local,(2.9,(954,469,927)),(4.65,(956,490,592))),slot)
            focus(c,p,(732,513,224,29),local,4.25,8.9,color,slot)
        elif not k and local>3.7:
            # Matched example from the already extracted portable directory.
            sec=min(20.7,13.96+local-3.7)
            p=lens(c,scene(pl,'reels/rfolders.mp4',sec),
                   move(local,(3.7,(428,179,854)),(5.42,(323,177,483))),slot)
            focus(c,p,(173,178,156,25),local,4.49,join,color,slot)
        else:
            sec=1.3 if k else min(10.18,7.05+t)
            eye=(661,579,734) if k else (653,462,730)
            p=lens(c,scene(pl,'reels/rselect.mp4',sec),eye,slot)
            rect=(346,475,137,58) if k else (345,338,354,50)
            focus(c,p,rect,local,.51,2.9 if k else 3.7,color,slot)
        c.restore()
        s=arrive(t,.35+k*.12,.51)
        write(c,'已有 PCL2 或 HMCL' if k else '第一次在 Windows 上装',
              44,560+(1-s)*24,39,color,'Bold',763,s)
        write(c,'保留压缩包，直接导入启动器' if k else '解压外层，再开 Start-Motiquies.cmd',
              44,623+(1-s)*14,35,TEXT,'Medium',790,s)
        end(c)


def downloads(pl,c,fr):
    """Keep the full native Win+E / Downloads click. Only the companion changes."""
    import continuity
    i=pl.i
    j,a,d=where(i,fr)
    if not j:
        return continuity.draw(pl,c,fr)
    from cinema import camera, picture as screen, blendpose, herm, movie, place
    from sequences import LEFT as native
    t=fr/60
    slide_title(c,i,t,'位置说明')
    prev=continuity.change((3,7,0,0))
    current=continuity.change((3,7,1,0))
    real=movie(pl,current,a)
    w,h=real.width(),real.height()
    # Use the same transform as the adjacent continuous shot so the screen
    # does not jump when the explanation begins.
    start=camera(w,h,prev.rect,prev.lens,native)
    finish=camera(w,h,current.rect,current.lens,native)
    pos=blendpose(start,finish,herm((a-d+1.6)/1.26))
    screen(c,real,pos,w,h,native)
    if .05<a<d-1.56:
        pt=place(pos,(21,148,127,25))
        if inside(pt,native):
            atom(c,*pt,a-.05,arrive(a,.05,.28)*(1-blend(a,d-1.92,.32)),JADE)
    elif a>d-.6:
        pt=place(pos,(174,145,235,23))
        if inside(pt,native):
            atom(c,*pt,a-d+.60,arrive(a,d-.6,.28)*(1-blend(a,d-.21,.2)),JADE)
    # Explanatory cards, no simulation of the unrecorded property dialog.
    steps(c,a,i,(
        (0,'看现在的位置','右击「下载」→ 属性 → 位置'),
        (1.74,'只在需要搬家时','移动 → 选新建的空目录'),
        (3.77,'应用后核对文件','按提示转移，先保留原件'),
    ))


def installation(pl,c,fr):
    """Discuss a real PCL task manager capture; never animate a fake counter."""
    i=pl.i
    split=i.local[1]/60
    t=fr/60
    slide_title(c,i,t,'任务页截图')
    eye=move(t,(0,(432,257,864)),(1,(447,198,685)),
             (2.95,(447,198,685)),(4.11,(451,255,580)),
             (split,(451,255,580)),(split+1.42,(297,317,552)),
             (split+3.6,(297,317,552)),(split+5.32,(428,253,838)))
    pt=take(pl,c,'stills/shot-04-08.png',0,eye)
    focus(c,pt,(245,109,175,77),t,.52,3.2)
    focus(c,pt,(247,189,216,100),t,3.38,split-.03)
    focus(c,pt,(245,339,161,30),t,split+.08,split+2.63,WARM)
    focus(c,pt,(26,358,151,71),t,split+2.86,i.frames/60-.05,WARM)
    steps(c,t,i,(
        (0,'先拆包，读取清单','勾号表示这个任务已完成'),
        (3.17,'再从网上补文件','游戏资源和模组分别下载'),
        (split,'等待安装完成','示例里还有三份文件'),
        (split+3.5,'中断就按原因查','安装失败看 12A，拦截看 11'),
    ))


def standard(pl,c,fr):
    i=pl.i
    t=fr/60
    slide_title(c,i,t,'Windows 10 实拍')
    # One native sequence from opening View to the .zip suffix appearing.
    # No foreign launcher window or cropped screenshot as a stand-in.
    eye=move(t,(.13,BASE),(.88,(494,269,948)),(1.94,(466,253,897)),
             (3.24,(637,148,522)),(5.84,(637,148,522)),(7.15,(343,193,686)),
             (8.67,(343,193,686)),(10.36,(295,216,368)))
    pt=take(pl,c,'reels/rext.mp4',10.41+t,eye)
    focus(c,pt,(164,22,48,24),t,.43,1.46)
    focus(c,pt,(655,79,100,28),t,2.45,5.80)
    focus(c,pt,(176,237,216,27),t,6.71,i.frames/60-.09)
    steps(c,t,i,(
        (0,'先看文件夹','下载记录里找文件夹图标'),
        (2.18,'显示文件扩展名','Windows 11 在「查看 → 显示」'),
        (6.57,'选 CurseForge.zip','不用另装 CurseForge 软件'),
        (9.71,'保持压缩包完整','整个 ZIP 交给启动器导入'),
    ),OCEAN)


def hmcl(pl,c,fr):
    i=pl.i
    t=fr/60
    split=i.local[1]/60
    slide_title(c,i,t,'已安装实例示例')
    # Stay within the real HMCL window. The lower-right button in this
    # capture is 52 px lower than the control in the earlier draft.
    eye=move(t,(0,(959,540,866)),(1.76,(781,423,490)),(split-.53,(781,423,490)),
             (split+.70,(959,540,866)),(split+1.87,(1136,655,487)))
    pt=take(pl,c,'surround/hmplayhome.png',0,eye)
    focus(c,pt,(565,373,188,52),t,.28,split-.41)
    focus(c,pt,(1105,702,237,65),t,split+.62,i.frames/60-.03)
    steps(c,t,i,(
        (0,'点击左上角的账户','微软登录或用自己的网名'),
        (2.1,'离线账号也能进服','安装和联机都需要网络'),
        (split,'确认实例再启动','实拍旧名字可能带版本号'),
    ),OCEAN)


def verify(pl,c,fr):
    # In 04 the previous insert cut back to PCL2 after showing HMCL.
    # End each route on its own launcher.
    i=pl.i
    t=fr/60
    split=i.local[1]/60
    use_hmcl=i.episode=='04'
    slide_title(c,i,t,'旧包实拍')
    if t<split:
        eye=move(t,(.87,BASE),(2.29,(963,522,1085)),(3.41,(963,522,1085)),
                 (4.87,(693,663,520)),(7.23,(693,663,520)),(8.67,(963,522,1085)))
        pt=take(pl,c,'surround/neo4.png',0,eye)
        focus(c,pt,(533,693,168,26),t,1.13,5.66)
        focus(c,pt,(533,736,160,24),t,5.82,7.72,OCEAN)
    else:
        a=t-split
        if use_hmcl:
            name='surround/hmplayhome.png'
            eye=move(a,(.41,(959,540,866)),(1.92,(1136,655,487)))
            rect=(1105,702,237,65)
        else:
            name='surround/testing.png'
            eye=move(a,(.41,(957,511,1080)),(1.92,(743,644,577)))
            rect=(546,654,270,65)
        pt=take(pl,c,name,0,eye)
        focus(c,pt,rect,a,.47,i.frames/60-split-.05)
    steps(c,t,i,(
        (0,'主菜单看实际版本','Motiquies 后面的数字'),
        (5.69,'再看游戏本体版本','Minecraft 和整合包分开看'),
        (split,'下次打开 '+('HMCL' if use_hmcl else 'PCL2'),'选原实例，进服看 07'),
    ),PLUM)


BASICS = {(1,2):launcher, (1,3):folder, (2,6):automatic, (2,7):manual,
          (3,7):downloads, (11,26):comparison}
