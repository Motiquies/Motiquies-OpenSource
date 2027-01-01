"""Episode 00: draw the three journeys on a moving stretch of the harbour."""
from pen import *
from choreography import glide, arrive, action
import folio as mat

TEAL = 0xFF007774
BLUE = 0xFF325BA8
PLUM = 0xFF884477
AMBER = 0xFF92461C
MINT = 0xFFE4F6F1


def icon(c, kind, x, y, ink, u, size=1):
    """Pictograms for signposts only. The devices in the room retain their real screens."""
    if u <= 0:
        return
    save(c, x, y, size * (0.88 + 0.12*u), 0, u)
    def arc(*pts, n=0):
        curve(c, pts, ink, 4.5, glide((u-0.15*n)/(1-0.15*n)))
    def frame(a, b, w, h, r=6):
        box(c, a, b, w, h, r, None, ink, 4.4, u)
    if kind == 'desktop':
        frame(-30,-25,60,40)
        arc((0,16),(0,24),n=1)
        arc((-15,25),(15,25),n=2)
    elif kind == 'phone':
        frame(-17,-31,34,62,8)
        arc((-6,23),(6,23),n=2)
    elif kind in ('update','restore'):
        arc((21,-14),(7,-36,-29,-22,-24,5),(-21,28,11,32,22,13))
        arc((23,-28),(22,-12),(6,-13),n=1)
        arc((0,-11),(0,2),(9,8),n=2)
    elif kind == 'safety':
        arc((0,-29),(24,-19),(24,0),(22,19,0,29),(-22,19,-24,0),(-24,-19),(0,-29))
        arc((-10,-1),(-3,7),(11,-9),n=2)
    elif kind == 'download':
        arc((0,-28),(0,10))
        arc((-13,-4),(0,10),(13,-4),n=1)
        arc((-25,11),(-25,24),(25,24),(25,11),n=2)
    elif kind == 'connect':
        arc((-26,4),(-12,-10),(5,-27,27,-4,12,12),(4,20))
        arc((26,-4),(12,10),(-5,27,-27,4,-12,-12),(-4,-20),n=1)
        arc((-8,8),(8,-8),n=2)
    elif kind == 'folder':
        arc((-29,23),(-29,-22),(-9,-22),(0,-13),(29,-13),(29,23),(-29,23))
        arc((-27,-4),(27,-4),n=1)
    elif kind == 'web':
        frame(-29,-23,58,46,6)
        arc((-28,-10),(28,-10),n=1)
        arc((-16,7),(-8,7),n=2)
        arc((1,7),(17,7),n=2)
    elif kind == 'zip':
        frame(-21,-29,42,58)
        for k in range(5):
            x0 = -6 if k%2==0 else 0
            arc((x0, -23+k*7),(x0+6, -23+k*7),n=k%3)
        frame(-5,11,10,10,3)
    elif kind == 'play':
        arc((-15,-21),(21,0),(-15,21),(-15,-21))
    elif kind == 'chat':
        arc((-27,-23),(27,-23),(27,12),(1,12),(-15,26),(-15,12),(-27,12),(-27,-23))
        arc((-14,-6),(14,-6),n=1)
    elif kind == 'warning':
        arc((-28,23),(0,-27),(28,23),(-28,23))
        arc((0,-8),(0,5),n=1)
        dot(c,0,14,2.6,ink,q=u)
    elif kind == 'check':
        arc((-22,1),(-7,16),(22,-16))
    elif kind == 'bin':
        arc((-19,-13),(-16,25),(16,25),(19,-13))
        arc((-26,-18),(26,-18),n=1)
        arc((-8,-26),(8,-26),n=1)
        for a in (-6,6):
            arc((a,-5),(a,15),n=2)
    else:
        frame(-22,-28,44,56)
        for j,w in enumerate([23,23,13]):
            arc((-11,-13+12*j),(-11+w,-13+12*j),n=j+1)
    c.restore()


def heading(c,t,title,hint):
    from overture import mark
    q=arrive(t,0.07,0.58)
    y=42 + 25*(1-q)
    mat.card(c,74,y,1772,126,31,white,q,1.35)
    mark(c,120,y+26,320,t-0.08,q,1.05)
    tx(c,title,511,y+84,59,mat.deep,'Bold','l',720,q)
    tx(c,hint,1797,y+79,36,TEAL,'Medium','r',564,arrive(t,0.34,0.49))


def station(c,x,y,key,words,accent,t,wait,w=320,h=84):
    q=arrive(t,wait,0.55)
    if not q:
        return
    y+=19*(1-q)
    box(c,x,y-h/2,w,h,22,alpha(mat.pair(accent,white,0.90),q))
    centered(c,key,x+54,y,41,accent,'Bold',86,q)
    tx(c,words,x+114,y+13,38,mat.deep,'Medium','l',w-132,q)


def map_scene(c,t,L,feeds):
    from overture import of, sub, pullout, st
    sea=feeds[3]
    of(c,sea((sea.n-2)*(0.14+0.44*t/L)),0,0,W,H)
    if t < 0.68:
        c.saveLayerAlpha(None,round(255*(1-glide(t/0.67))))
        pullout(c,2.6+t)
        c.restore()
    heading(c,t,"跟着哪条路线看","选自己这行，沿着线往右看")
    q=arrive(t,0.26,0.57)
    top=200+32*(1-q)
    mat.card(c,74,top,1772,634,40,white,q,1.5)
    routes=[
        ('desktop','电脑新手','鼠标还不熟，先看 01','02','便携版安装',TEAL),
        ('phone','安卓新手','用手机安装和启动','06','手机安装',BLUE),
        ('update','老玩家','沿用原来的游戏','10','自动更新',PLUM),
    ]
    for j,(kind,label,subline,code,what,accent) in enumerate(routes):
        y=top+128+j*190
        at=0.42+j*0.32
        u=arrive(t,at,0.57)
        if not u:
            continue
        dot(c,175,y,50,alpha(mat.pair(accent,white,0.9),u))
        icon(c,kind,175,y,accent,u)
        tx(c,label,257-12*(1-u),y-3,46,mat.deep,'Bold','l',370,u)
        tx(c,subline,257,y+49,32,mat.slate,'Medium','l',356,arrive(t,at+0.1,0.5))
        line(c,(607,y),(666,y),alpha(accent,u),6,glide((t-at)/0.48))
        station(c,665,y,code,what,accent,t,at+0.23,354)
        mid=top+318
        points=[(1020,y),(1052,y),(1164,y,1110,mid,1216,mid),(1250,mid)]
        curve(c,points,accent,6,glide((t-at-0.45)/0.91))
    a=arrive(t,1.75,0.58)
    x=1283+22*(1-a)
    y=top+318
    dot(c,1244,y,15,white,TEAL,6,a)
    tx(c,"大家在这里会合",x,y-149,41,TEAL,'Bold','l',490,a)
    for j,(key,title) in enumerate([('07','绑定和进服'),('08','移动和查配方'),('09','画面与地图')]):
        station(c,x,y-76+110*j,key,title,TEAL,t,1.89+0.17*j,486)
    sub(c,1,t,L)
    if t>L-0.64:
        # Return to the same physical desk pose used by the next continuous camera move.
        c.saveLayerAlpha(None,round(glide((t-L+0.64)/0.64)*255))
        st.world(c,feeds[0](min(feeds[0].n-2,t*feeds[0].fps)),feeds[2](t*feeds[2].fps*0.34),
                 st.deskview(70,115,855,0.008))
        c.restore()


def help_map(c,t,L,movie):
    from overture import of, sub
    of(c,movie((movie.n-2)*t/(L+10.1)),0,0,W,H)
    heading(c,t,"遇到问题再来这里","解决后，回到刚才那一步")
    groups=[
        ('download','安装卡住了',BLUE,[('12','压缩包下载失败'),('12A','启动器缺文件'),('12B','手机闪退或黑屏'),('02B','保留 360 安装')]),
        ('safety','突然弹出窗口',AMBER,[('01A','弹窗和多装的软件'),('11','下载被拦截'),('11A','核对文件是否完整'),('11B','防火墙提示')]),
        ('restore','以前可以玩的',PLUM,[('10','先开原来的游戏'),('10A','自动更新失败'),('10B','找回旧设置'),('10C','清理多余副本')]),
    ]
    for j,(kind,label,ink,rows) in enumerate(groups):
        at=0.25+j*0.24
        u=arrive(t,at,0.72)
        x=74+598*j
        y=186+42*(1-u)
        mat.card(c,x,y,576,455,32,white,u,1.2)
        icon(c,kind,x+72,y+76,ink,u)
        tx(c,label,x+132,y+91,47,mat.deep,'Bold','l',422,u)
        for n,(key,name) in enumerate(rows):
            station(c,x+34,y+146+n*82,key,name,ink,t,at+0.3+n*0.15,508,76)
    u=arrive(t,1.5,0.68)
    y=661+22*(1-u)
    mat.card(c,74,y,1772,195,30,white,u,1.25)
    for j,(key,text) in enumerate([('12C','连不上服务器'),('13','截图和找日志'),('13A','走动掉帧')]):
        station(c,108+598*j,y+52,key,text,TEAL,t,1.62+j*0.13,507,76)
    for j,(key,text) in enumerate([('01B','更换安全软件'),('01C','安装常用工具'),('01D','看懂扫描结果')]):
        station(c,108+598*j,y+140,key,text,AMBER,t,2.05+j*0.13,507,76)
    sub(c,5,t,L)


def install():
    import overture as o
    import returning
    o.ROUTE_MAP=map_scene
    o.DESKTOP_APPS="PCL2   或   HMCL"
    o.DESKTOP_RANGE="03 / 04"
    o.RETURN_STEP=("10","老玩家先看这里","自动更新和数据迁移")
    o.directory=help_map
    o.CLIPS[1:]=[
        ("三条路线总览","先选人群","第一次用电脑看 01，会用电脑从 02 开始。安卓看 06。玩过旧版先看 10，通常不用重装。"),
        ("选一条安装路线","电脑或安卓","电脑新手用 02。已经有 PCL2 或 HMCL，分别看 03 或 04。手机只看 06。"),
        ("第一次来本服","新玩家","第一次来本服看 07，能进服就从 08 开始玩。已绑定的老玩家可直接看 10。"),
        ("原来的游戏还能用吗","老玩家","原实例先试自动更新。另装了新版本，用 10B 导入旧资料。核对没问题，再看 10C 清理副本。"),
        ("按现象找排错短片","按需查阅","按暂停，找到你碰到的情况。问题解决后回原处继续。这些短片不用挨个看。"),
    ]
    returning.MILESTONES[0]=("下一站，海滨","挑适合自己的一条路线开始",
                             [(2,"电脑安装"),(6,"安卓安装"),(10,"老玩家更新")])
    o.T[0].points=[(f,name) for f,(name,*_) in zip(o.SLOTS[1:6],o.CLIPS[1:])]
