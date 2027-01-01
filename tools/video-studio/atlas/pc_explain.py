"""One shared memory model and a live file journey for desktop lesson 01.

In atlas_extensions.render_extension, offer draw() the frame before pc_guide.
The physical illustration is explicitly illustrative. The file journey only
uses real pixels from local recordings or the supplied stills. Frame time,
episode order, map and subtitles belong to the existing edit.
"""
from pen import (
    R, alpha, box, curve, dot, grad, line, mix, path, pic, sk,
    stroke, white,
)
from review_motion import (
    DEEP, JADE, OCEAN, TEXT, WARM, arrive, blend, mat, paper, slide_title, write,
)
from pc_guide_scenes import focus, lens, move, scene
from director import subtitle

_BLUE = 0xff2667ae
_GREEN = 0xff01877c
_ORANGE = 0xffc86a24
_DARK = 0xff153852
_NEUTRAL = 0xffe8f3f9
_BASIS = (152, 1616)       # left edge and usable span of the module
_BOARD = (89, 309, 1742, 238)


def _gate(t, at, until, span=.31):
    return arrive(t, at, span) * (1 - blend(t, until - span, span))


def _ink(c, s, x, y, sz, tone, width, q=1, align='c', weight='Bold'):
    if q > .001:
        write(c, s, x, y + (1 - q)*12, sz, tone, weight, width, q, align)


def _lead(c, x0, y0, x1, y1, q, color, w=4):
    if q <= .001:
        return
    h = (y1-y0)*.62
    curve(c, [(x0, y0), (x0, y0+h, x1, y1-h, x1, y1)], color, w, q)


def _brace(c, x, end, y, cx, bottom, tone, q):
    """Tie each name to its share of the single physical device."""
    if q < .001:
        return
    center = (x+end)*.5
    for edge, sign in ((x, 1), (end, -1)):
        curve(c, [(edge, y), (edge, y+7),
                  (edge, y+23, edge+sign*16, y+23), (center, y+23)],
              tone, 3, blend(q, 0, .72))
    _lead(c, center, y+23, cx, bottom, blend(q, .48, .52), tone)
    dot(c, cx, bottom, 6, tone, q=blend(q, .69, .31))


def _board(c, count, sys_use, other_use, game_use, opacity=1):
    """Three disjoint users in normalized physical coordinates. Holes are free."""
    if opacity < .002:
        return
    x,y,w,h = _BOARD
    p,inner = _BASIS
    gap = 10 if count==16 else 12
    step = inner/count
    c.save()
    c.translate(0,(1-opacity)*28)
    mat.drop(c, x, y+6, w, h, 27, .88*opacity)
    # PCB outline, retaining notches at both ends and an offset key.
    a,b = x+w,y+h
    board=path([(x+23,y),(a-23,y),(a,y,a,y+23),
                (a,y+89),(a-19,y+93),(a-19,y+120),(a,y+124),
                (a,b-23),(a,b,a-23,b),(1087,b),(1087,b-28),
                (1074,b-35,1061,b-28),(1061,b),(x+23,b),(x,b,x,b-23),
                (x,y+124),(x+19,y+120),(x+19,y+93),(x,y+89),
                (x,y+23),(x,y,x+23,y)], True)
    c.drawPath(board,grad(x,y,x+w,b,
        alpha(0xff265575,opacity),alpha(_DARK,opacity),alpha(0xff1e515e,opacity)))
    stroke(c,board,alpha(0xff0c3041,opacity),2)
    for xx in (x+32,a-32):
        for yy in (y+33,b-60):
            dot(c,xx,yy,8,alpha(0xffb6ccd7,opacity))
            dot(c,xx,yy,4,alpha(_DARK,opacity))
    for k in range(67):
        xx=126+k*24.9
        if 1041<xx<1092:
            continue
        box(c,xx,b-25,18.4,24,2,alpha(0xffedc37e,opacity))
        line(c,(xx+4,b-21),(xx+4,b-8),alpha(0xffffe1a6,opacity),1.7)
    # Incoming allocations advance edge-to-edge; no cross-fading different
    # occupants or shrinking the physical capacity as a program closes.
    spans=((0,sys_use,_BLUE),
           (sys_use,sys_use+other_use,_ORANGE),
           (count-game_use,count,_GREEN))
    for k in range(count):
        xx=p+k*step+gap*.5
        cw=step-gap
        top=y+34
        for v in (.29,.5,.71):
            mid=xx+cw*v
            bend=(v-.5)*42
            curve(c,[(mid,top+124),(mid,top+137),
                     (mid+bend,top+153),(mid+bend,top+168)],
                  alpha(0xff7ea6b8,opacity*.63),1.7)
            dot(c,mid+bend,top+168,3.4,alpha(0xffbddae2,opacity))
        box(c,xx,top,cw,124,10,alpha(_NEUTRAL,opacity))
        c.save()
        c.clipRRect(sk.RRect.MakeRectXY(R(xx,top,cw,124),10,10),True)
        for left,right,hue in spans:
            lo=max(0,left-k)
            hi=min(1,right-k)
            if lo>=hi:
                continue
            clip=R(xx+cw*lo-.25,top,cw*(hi-lo)+.5,124)
            c.drawRect(clip,grad(xx,top,xx,top+124,
                alpha(mat.pair(hue,white,.14),opacity),alpha(hue,opacity)))
        line(c, (xx+10,top+8), (xx+cw-10,top+8), alpha(white,.35*opacity), 2)
        dot(c,xx+cw-14,top+109,4,alpha(_DARK,.25*opacity))
        c.restore()
    c.restore()


def _memory_case(c, age, count, intro):
    # Independent examples. Only the user-facing *limits* have numbers.
    # The colored spans illustrate usage, never sampled or recommended shares.
    first=count==8
    cap=4 if first else 6
    system=(2 if first else 3.25)*arrive(age,-.06,.67)
    browser=(1 if first else 3.1)*arrive(age,.04,.79)
    running=blend(age,.56,1.54)
    closing=blend(age,3.68,1.25)
    if first:
        running*=1-closing
    else:
        browser*=1-closing
    game=(cap-.42)*running
    assert 0<=system+browser+game<=count and game<=cap
    left,span=_BASIS
    unit=span/count
    game_start=left+unit*(count-cap)
    sys_end=left+unit*(2 if first else 3.25)
    app_end=sys_end+unit*(1 if first else 3.10)
    # A new computer is a new piece of hardware, never a setting that changes
    # an 8 GB machine into a 16 GB one.
    _ink(c, '整机 8 GB' if first else '整机 16 GB', 108,224,62,DEEP,380,intro,'l')
    _ink(c, '独立显卡示例' if first else '另一台电脑', 487,219,37,TEXT,348,intro,'l','Medium')
    _ink(c, '能正常玩，就保留自动分配',1808,218,39,JADE,810,intro,'r')
    diag=arrive(age, .08,.48)
    _ink(c,'所有程序共用这份内存',113,280,32,TEXT,617,diag,'l','Medium')
    _ink(c,'每格约 1 GB',1352,280,31,TEXT,307,diag,'r','Medium')
    box(c,1425,253,44,28,6,alpha(_NEUTRAL,diag),alpha(TEXT,diag),2)
    _ink(c,'空白表示可用内存',1494,280,31,TEXT,323,diag,'l','Medium')
    _board(c,count,system,browser,game,intro)
    # Brackets remain anchored to the budget when usage changes, so the
    # shrinking fills cannot be mistaken for the numerical setting changing.
    rows=[
      (left+6,sys_end-5,314,'系统和其他程序',OCEAN,'一直在用',0),
      (sys_end+5,app_end-4,730,'浏览器',WARM,
       '正在运行' if first or age<4.18 else '已经关闭',.08),
      (game_start+6,left+span-6,1433,'游戏内存上限',JADE,
       '4096 MB' if first else '6144 MB',.15),
    ]
    for k,(x0,x1,x,label,tone,note,delay) in enumerate(rows):
        u=arrive(age,delay,.68)
        v=arrive(age,delay+.18,.50)
        col=tone if not (k==1 and not first) else mat.pair(tone,TEXT,closing)
        _brace(c,x0,x1,560,x,620,col,u)
        _ink(c,label,x,678,42,col,510,v)
        reveal=v
        if k==1 and not first:
            reveal*= 1-blend(age,3.96,.22) if age<4.18 else arrive(age,4.18,.26)
        _ink(c,note,x,734,44 if k==2 else 33,col if k==2 else TEXT,454,
             reveal,'c','Bold' if k==2 else 'Medium')
    if first:
        actions=((.12,3.53,'游戏启动，按需占用内存',JADE),
                 (3.53,7.0,'退出游戏后，内存重新空出来',JADE))
    else:
        actions=((.12,3.53,'上限设得越高，留给系统的余地可能越少',JADE),
                 (3.53,7.0,'关掉闲置的浏览器，空余内存就会增加',WARM))
    for start,stop,message,hue in actions:
        q=_gate(age,start,stop,.38)
        _ink(c,message,960,822,40,hue,1610,q)


def _memory(pl,c,fr):
    i=pl.i
    t=fr/60
    cut=i.local[1]/60
    slide_title(c,i,t,'用量示意')
    swap=blend(t,cut-.34,.75)
    # Slide two physical machines through the same crop. The title and the
    # original caption are outside the crop, so neither can be obscured.
    for k,width in enumerate((8,16)):
        offset=(k-swap)*1920
        if abs(offset)>=1920:
            continue
        c.save()
        c.clipRect(R(0,133,1920,727))
        c.translate(offset,0)
        age=t if not k else max(0,t-cut+.34)
        _memory_case(c,age,width,arrive(t,-.05,.47))
        c.restore()


# Two independent file paths, then a shared final stretch. The expanding
# line is an explanation of how a file moves, not a download progress bar.
_RAIL_X=(224,592,957,1228,1408,1730)
_FOLDERS='reels/rfolders.mp4'
_PAGE='reels/rselect.mp4'
_HMCL='reels/rchmcomplete.mp4'


def _route(c,t,switch,common):
    x0,x1,x2,x3,x4,x5=_RAIL_X
    mid=245
    for row,(hue,y,s,names,starts) in enumerate((
        (JADE,199,t,('PCL2 便携 ZIP','解压外层','运行启动脚本'),(.14,2.07,4.29,6.94)),
        (OCEAN,282,t-switch,('标准 ZIP','保持完整','用启动器导入'),(.06,1.02,2.85,7.28)),
        (JADE,mid,t-common,('联网补文件','游戏主菜单'),(0,2.42)),
    )):
        if row<2:
            a=(x0,y)
            to=(((x1,y),),((x2,y),),((x2+180,y,x3-147,mid,x3,mid),))
            marks=(x0,x1,x2)
        else:
            a=(x3,mid)
            to=(((x4,mid),),((x5,mid),))
            marks=(x4,x5)
        row_q=arrive(t,-.05+row*.055,.67)
        active=1
        if row<2:
            active=1-blend(s,starts[-1]+.17,1.07)
        color=mat.pair(hue,TEXT,.39*(1-active))
        base=mat.pair(TEXT,white,.69)
        start=a
        for j,segment in enumerate(to):
            cur=segment[-1][-2:]
            depart=starts[j+(row!=2)]
            track=path((start,*segment))
            stroke(c,track,alpha(base,row_q),7)
            u=blend(s,depart,.94 if row==2 else 1.15)
            if u:
                stroke(c,track,alpha(color,.80*row_q),7,u)
                if u<.999:
                    unit=sk.PathMeasure(track,False)
                    pt,_=unit.getPosTan(unit.getLength()*u)
                    dot(c,pt.x(),pt.y(),12,color,white,3)
            start=cur
        ty=(172,342,206)[row]
        for k,(txt,x) in enumerate(zip(names,marks)):
            u=arrive(t,.08*k+.055*row,.55)
            step=starts[k]+(.51 if k>0 or row==2 else 0)
            reached=arrive(s,step,.67)
            hot=reached*active
            if k+1<len(marks):
                hot*=1-blend(s,starts[k+1]+.04,.55)
            tint=mat.pair(TEXT,color,reached)
            dot(c,x,y,13+6*hot,alpha(mat.pair(white,color,reached),u),
                alpha(mat.pair(base,color,reached),u),3)
            dot(c,x,y,5.3+1.5*hot,alpha(white,u*reached))
            _ink(c,txt,x,ty,34+3*hot,tint,320,u)
    dot(c,x3,mid,10,mat.pair(TEXT,JADE,arrive(t,7.74,.63)),white,2)


def _row_image(pl,name):
    # Keep detached magnifications from changing the read position of the
    # folder take. Extract only the original file line; never re-type it.
    source={
        'portable':(10.66,(174,145,231,23)),
        'folder':(10.66,(174,208,215,22)),
        'cmd':(14.19,(174,178,150,23)),
        'standard':(10.66,(174,259,212,25)),
    }
    if not hasattr(pl,'_pc_rows'):
        pl._pc_rows={}
        for key,(sec,area) in source.items():
            img=scene(pl,_FOLDERS,sec)
            pl._pc_rows[key]=img.makeSubset(sk.IRect.MakeXYWH(*area))
    return pl._pc_rows[name]


def _row(c,pl,kind,x,y,u,limit=493):
    # Enlarge one exact Explorer row on the outside of the recording.
    # Its aspect ratio stays the same throughout take-off and landing.
    if u<.002:
        return
    img=_row_image(pl,kind)
    w=min(limit,img.width()*2.54)
    h=w*img.height()/img.width()
    dx=x+28*(1-u)
    paper(c,dx-10,y-10,w+20,h+20,u,white,13)
    pic(c,img,dx,y,w,h,u)


def _caption(c,x,y,upper,primary,extra,color,u):
    if u<.001:
        return
    _ink(c,upper,x,y,32,color,481,u,'l')
    _ink(c,primary,x,y+74,48,DEEP,500,u,'l')
    _ink(c,extra,x,y+132,35,TEXT,484,u,'l','Medium')


def _details(c,pl,t,switch,common):
    # The recording is the entire left-hand object. Labels and the original
    # file strip sit on the other side of the seam, never on top of its text.
    x=1341
    u=_gate(t,-.1,switch,.32)
    if u:
        _ink(c,'02',x,460,76,JADE,158,u,'l')
        _ink(c,'第一次装',x+136,457,41,TEXT,340,u,'l')
        for k,(start,stop,tag,item,action,note) in enumerate((
          (0,3.65,'官网下载','portable','先找便携包','文件名里有 portable'),
          (3.65,5.94,'解压外层后','folder','打开同名文件夹','「类型」一栏写着文件夹'),
          (5.94,switch,'在文件夹里','cmd','双击启动脚本','让脚本启动 PCL2'),
        )):
            h=_gate(t,start,stop,.29)
            _caption(c,x,548,tag,action,note,JADE,h)
            _row(c,pl,item,x,740,h)
    a=t-switch
    u=_gate(a,0,common-switch,.28)
    if u:
        _ink(c,'03',x,464,61,OCEAN,100,u,'l')
        _ink(c,'PCL2',x+88,462,36,TEXT,130,u,'l')
        _ink(c,'04',x+237,464,61,OCEAN,100,u,'l')
        _ink(c,'HMCL',x+328,462,36,TEXT,161,u,'l')
        for start,stop,tag,action,note in (
            (0,1.84,'已有启动器','只下载标准包','保留 .zip 后缀'),
            (1.84,5.14,'HMCL 实拍 · 加速','导入本地整合包','到下载目录找这个文件'),
            (5.14,common-switch,'HMCL 实拍 · 加速','选完整的 ZIP','文件名里有 CurseForge'),
        ):
            h=_gate(a,start,stop,.28)
            _caption(c,x,548,tag,action,note,OCEAN,h)
        _row(c,pl,'standard',x,740,u)
    z=t-common
    for start,stop,heading,action,note,guide,detail in (
        (.57,3.11,'两种方式','首次都要联网','启动器继续下载文件','PCL2 任务页','另一份安装记录'),
        (3.11,6.68,'游戏主菜单','核对游戏版本','看左下角 Motiquies','旧包实拍','以自己画面为准'),
        (6.68,10.4,'已经装好','选择加入服务器','下一步是绑定和登录','07','继续看进服'),
    ):
        h=_gate(z,start,stop,.34)
        if h<.002:
            continue
        _caption(c,112,470,heading,action,note,JADE,h)
        line(c,(112,661),(529,661),alpha(JADE,.4*h),3,h)
        _ink(c,guide,112,733,46,JADE,451,h,'l')
        _ink(c,detail,112,791,32,TEXT,450,h,'l','Medium')


def _segment(pl,c,k,t,switch,common,slot):
    # Rectangles and camera coordinates are always in *source* pixels.
    # Never redraw a window, a progress value, a selected row or a pointer.
    rects=()
    hue=JADE
    if k==0:
        src=_PAGE
        sec=7.05+min(2.57,t)
        eye=move(t,(.05,(670,488,875)),(1.2,(651,422,692)),(2.33,(651,422,692)))
        rects=(((348,351,329,53),.30,2.47),)
    elif k==1:
        src=_FOLDERS
        # One continuous take. The ZIP, the resulting plain folder, and
        # the folder opening are all part of this recording.
        sec=8.74+(t-2.46)
        eye=move(t,(2.46,(482,169,964)),(3.39,(399,159,558)),
                 (4.22,(399,159,558)),(5.17,(408,177,558)),
                 (5.87,(408,177,558)),(6.28,(353,194,636)),
                 (7.43,(273,189,372)))
        rects=(((174,144,232,26),2.85,3.75),
               ((174,209,458,25),3.93,5.72),
               ((174,178,151,24),6.18,switch-.09))
    elif k==2:
        src=_PAGE
        t=t-switch
        sec=1.3+max(0,t)
        # Frame only the official ZIP heading and metadata. Launcher names
        # in historical marketing copy are outside the operation.
        eye=move(t,(0,(585,444,586)),(.94,(521,487,399)))
        hue=OCEAN
        rects=(((347,482,146,48),.08,1.71),)
    elif k==3:
        src=_HMCL
        # A continuous local-import operation. Source 30 fps, output 60 fps.
        # Rate stays below 2x, including the click opening the file picker.
        rate=(27.04-13.3)/(common-switch-1.80)
        sec=13.3+max(0,t-switch-1.8)*rate
        sec=min(sec,27.04)
        t=sec
        eye=move(sec,(13.30,(961,531,899)),(14.63,(956,532,572)),
                 (15.22,(956,532,572)),(16.11,(1002,473,968)),
                 (17.11,(1002,473,968)),(18.67,(1066,491,578)),
                 (19.54,(1066,491,578)),(20.53,(994,478,849)),
                 (21.88,(884,516,529)),(23.28,(884,516,529)),
                 (24.56,(1001,640,1152)),(25.40,(1261,747,496)),
                 (26.18,(1261,747,496)),(26.65,(961,509,1038)))
        hue=OCEAN
        rects=(((758,489,407,58),13.53,15.69),
               ((987,473,115,51),17.1,19.70),
               ((729,513,221,30),20.66,24.51),
               ((1294,777,98,33),24.76,26.22))
    elif k==4:
        src='stills/shot-04-08.png'
        t=t-common
        sec=0
        eye=move(t,(.14,(432,198,864)),(1.37,(424,200,538)),
                 (2.31,(424,200,538)),(3.1,(417,220,810)))
        rects=(((244,160,235,103),.72,3.),)
    else:
        src='surround/neo4.png'
        t=t-common
        sec=0
        eye=move(t,(3.24,(961,513,1731)),(4.19,(957,530,1398)),
                 (5.24,(740,677,578)),(6.60,(740,677,578)),
                 (7.76,(907,533,1027)),(8.46,(907,533,1027)),
                 (9.55,(955,525,1423)))
        rects=(((532,695,132,21),4.61,6.66),
               ((601,507,187,40),7.48,10.01))
    p=lens(c,scene(pl,src,sec),eye,slot)
    for rect,start,stop in rects:
        focus(c,p,rect,t,start,stop,hue,slot)


def _packages(pl,c,fr):
    i=pl.i
    t=fr/60
    _,switch,common,_=(n/60 for n in i.local)
    slide_title(c,i,t,'旧包实拍')
    _route(c,t,switch,common)
    # As the two tracks join, move the same lens to the other end of the
    # diagram. This keeps the source dominant without drawing a second screen.
    merged=blend(t,common,.77)
    intro=arrive(t,-.12,.48)
    x=mix(85,644,merged)
    y=381+25*(1-intro)
    w,h=1191,450
    slot=x,y,w,h
    paper(c,x-9,y-9,w+18,h+18,1,white,26)
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(*slot),19,19),True)
    cuts=(0,2.46,switch,switch+1.80,common,common+3.11)
    cur=max(j for j,q in enumerate(cuts) if t>=q)
    # An editorial hand-off between sources slides a complete view aside.
    # During every real click the incoming recording is already stationary.
    hnd=blend(t,cuts[cur],.29) if cur else 1
    if hnd<1:
        c.save()
        c.translate(-w*hnd,0)
        _segment(pl,c,cur-1,cuts[cur]-.01,switch,common,slot)
        c.restore()
    c.translate(w*(1-hnd),0)
    _segment(pl,c,cur,t,switch,common,slot)
    c.restore()
    _details(c,pl,t,switch,common)


def draw(pl,b,c,fr):
    """Own only these two shots. Leave the preceding automatic-selection take untouched."""
    i=pl.i
    if getattr(i,'episode','')!='01':
        return False
    key=i.ch,i.index
    if key not in ((2,7),(11,26)):
        return False
    c.clear(white)
    c.save()
    try:
        if key==(2,7):
            _memory(pl,c,fr)
        else:
            _packages(pl,c,fr)
    finally:
        c.restore()
    subtitle(c,i,fr,False)
    return True
