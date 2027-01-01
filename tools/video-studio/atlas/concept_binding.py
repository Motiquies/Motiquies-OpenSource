"""Derive the command from the actual game prompt and follow it to the right place.
No real passwords, user chats, or working credentials enter the film.
"""
from concept_live import (TEAL,BLUE,INK,MUTED,AMBER,ROSE,ICE,HAIR,SOFT,
                          prep,blend,inside,band,mark,_pin)
from pen import (mix,pic,R,sk,surface,alpha,measure,centered,tx,dot,box,
                 white,loadpic,line,curve)
from math import sin,pi
from functools import lru_cache
from choreography import arrive,glide,group
from pc_story import _show
import folio as paper
import cinema

PROOF='/mc bind 123456'

@lru_cache(maxsize=20)
def phone(prefix):
    """The existing QQ teaching example. Change just its writing, by hand."""
    import conversations as chat
    b,s,c=surface(828,1800)
    c.scale(2,2)
    c.clear(0xFFF0F0F0)
    chat.room(c,21.,False,False,manual_text=prefix)
    chat.phoneclock(c)
    box(c,142,880,130,5,3,0xFF1B222D)
    return s.makeImageSnapshot().makeRasterImage()

def _lens(c,img,src,dst):
    r=16
    paper.card(c,dst[0]-4,dst[1]-4,dst[2]+8,dst[3]+8,r+3,white,1,1.04)
    inside(c,dst,r)
    pic(c,img,*dst,src=src)
    c.restore()

def _join(c,start,finish,t,a,span=.82,tone=BLUE):
    x,y=start;xx,yy=finish
    q=blend(t,a,span)
    if q<=0:return
    d=(x+xx)/2
    curve(c,[(x,y),(d,y,d,yy,xx,yy)],alpha(tone,.52),3.8,q)
    dot(c,x,y,7,tone,white,2)
    dot(c,xx if q==1 else x+(xx-x)*(.5*q*(3-3*q+2*q*q)),
        y+(yy-y)*q*q*(3-2*q),7,tone,white,2)

def _unit(c,x,y,a,b,op):
    if op<=0:return
    h=11
    line(c,(x,y),(x+b,y),alpha(a,op),4)
    for dx in (0,b):line(c,(x+dx,y),(x+dx,y-h),alpha(a,op),4)

# Four beats for /mc [space] and five for bind [space], then the six-digit example.
ENTER=(1.32,1.86,2.08,2.80,3.52,3.79,4.04,4.31,5.04,5.78,6.10,6.42,6.74,7.06,7.39)
def binding(p,c,fr):
    t,j,u,d=prep(p,c,fr,'手机操作示意',('两处各空一格','只换成你自己的六位数'))
    text=PROOF[:sum(t>=a for a in ENTER)]
    im=phone(text)
    pad=loadpic('stills/shot-08-01.png')
    cardy=151
    paper.card(c,64,cardy,1289,704,28,white,arrive(t,0,.5),1.2)
    # Source and destination are never the same device.
    mark(c,t,.01,709,207,'电脑上的绑定提示',40,INK,800,'Bold')
    slot=(97,258,1222,292)
    pos=cinema.aspect(1600,960,slot)
    target=cinema.camera(1600,960,(647,430,305,65),(567,350,467,181),slot,2.68)
    pose=cinema.blendpose(pos,target,blend(t,.03,1.15))
    cinema.picture(c,pad,pose,1600,960,slot)
    x,y,w,h=cinema.place(pose,(649,437,305,50))
    if t>1:
        cinema.atom(c,x,y,w,h,t-1,arrive(t,1,.28),TEAL)
    # Matching accents travel over the two spaces and then over the example digits.
    glyphs=((664,10,1.16,1.81),(678,43,1.81,2.25),(721,12,2.30,3.32),
            (733,63,3.35,4.73),(796,13,4.75,5.50))
    for xx,ww,lo,hi in glyphs:
        if lo<t<hi:
            l,by,rh,_=cinema.place(pose,(xx,481,ww,1))
            line(c,(l,by),(l+rh,by),AMBER if ww<=18 else TEAL,5,arrive(t,lo,.21))
    if t>=5.5:
        # Find the final six numerals from this exact capture, not a proportional-font guess.
        for n in range(6):
            a=ENTER[n+9]
            q=arrive(t,a-.18,.29)
            xx,yy,ww,_=cinema.place(pose,(810+21.28*n,481,15.1,1))
            if q>0:line(c,(xx,yy),(xx+ww,yy),BLUE,5,q)
    # The same text appears in the enlarged crop and in its real position in the example.
    init=arrive(t,.06,.58)
    rx,ry,w,h=1461,150,322,700
    group(c,init,x=47)
    box(c,rx-8,ry-8,w+16,h+16,45,0xFF172C43)
    inside(c,(rx,ry,w,h),38)
    pic(c,im,rx,ry,w,h)
    c.restore();c.restore()
    sx,sy,sw,sh=26,919,772,120
    boxx=rx+sx*w/828
    boxy=ry+sy*h/1800
    if t>.52:
        _pin(c,boxx,boxy,sw*w/828,sh*h/1800,t-.52,BLUE)
        _join(c,(boxx-2,boxy+sh*h/3600),(1253,716),t,.58,.64)
    q=blend(t,.60,.61)
    if q:
        # The magnifier is explicitly attached to the phone, not a second input window.
        r0=(boxx,boxy,sw*w/828,sh*h/1800)
        dest=(170,632,1074,1074*sh/sw)
        rect=[mix(a,b,q) for a,b in zip(r0,dest)]
        _lens(c,im,(sx,sy,sw,sh),rect)
    mark(c,t,.28,709,590,'手机上手动输入，照着自己的游戏画面打',31,BLUE,1099,'Bold',1-blend(t,1.86,.3))
    def explain(start,stop,cap,hue):
        mark(c,t,start,709,590,cap,32,hue,1099,'Bold',1-blend(t,stop-.25,.25))
    explain(2.16,3.45,'mc 后面空一格',AMBER)
    explain(3.45,4.61,'继续输入小写 bind',INK)
    explain(4.61,5.66,'bind 后面也空一格',AMBER)
    explain(5.66,8.37,'最后六位数字以你的游戏为准',BLUE)
    explain(8.4,11.5,'对一遍两处空格和数字，别发示例号码',AMBER)
    explain(11.5,16,'QQ 正式群和 Discord 的 #bot-calls，任选一处发送',TEAL)
    # Highlight spaces in the field, not in the submit button or the keyboard.
    if t>2.7:
        scale=2*1074/sw
        for ending,at in (('/mc',2.80),('/mc bind',5.04)):
            l=170+(29-sx/2+measure(ending,17))*scale
            size=measure(' ',17)*scale
            _unit(c,l-2,754,AMBER,size+4,arrive(t,at,.24))
    mark(c,t,.82,708,827,'以 QQ 正式群为例',28,MUTED,850,'Medium')

def two_names(p,c,fr):
    """Hold the two real rows in one view, then trace where each value goes."""
    t,j,u,sec=prep(p,c,fr,'PCL 实拍',('头像下看玩家名，启动按钮下看实例名','离线账号也要联网'))
    player=p.vid('reels/rplayer.mp4')
    # A single continuous movie replaces the old repeated 18.37–19.41 input.
    source=min(20.86,15.93+min(t,3.48)+max(t-3.48,0)*.35)
    im=player(source*player.fps)
    top=(543,527,265,40);bottom=(624,680,104,26);offline=(677,329,82,35)
    slot=(60,155,847,692)
    real=cinema.aspect(im.width(),im.height(),slot)
    focused=cinema.camera(im.width(),im.height(),top,(512,333,493,423),slot,2.64)
    shifted=cinema.camera(im.width(),im.height(),offline,(520,293,456,411),slot,2.64)
    pose=cinema.blendpose(real,focused,blend(t,.16,1.21))
    pose=cinema.blendpose(pose,shifted,blend(t,8.39,.90))
    cinema.picture(c,im,pose,im.width(),im.height(),slot)
    def project(rect):return cinema.place(pose,rect)
    def cue(rect,hue,a,b):
        r=project(rect)
        if a<t<b and cinema.inside(r,slot):
            cinema.atom(c,*r,t-a,arrive(t,a,.45)*(1-blend(t,b-.28,.28)),hue)
    cue(top,TEAL,1.07,8.43)
    cue(bottom,BLUE,4.88,8.47)
    cue(offline,TEAL,9.23,13.17)
    cue(top,TEAL,13.14,15.31)
    card=(1018,152,840,697)
    paper.card(c,*card,27,white,arrive(t,.15,.46),1.08)
    pivot=p.i.local[1]/60
    if t<pivot:
        carry=1-blend(t,pivot-.44,.44)
        group(c,carry,y=-23)
        for ix,(r,hue,question,item,label,ans,a,begin,roi) in enumerate((
                (top,TEAL,'谁在玩？','name','玩家名','进服时用这个名字',.48,3.57,(549,536,106,22)),
                (bottom,BLUE,'要开哪一份？','chest','实例名','选中保留原设置的那份游戏',4.44,5.42,(629,683,94,19)))):
            y=237+ix*343
            mark(c,t,a,1438,y,question,45,INK,726,'Bold')
            x0,y0,w0,h0=project(r)
            if t>begin-.44:
                _join(c,(x0+w0+4,y0+h0*.5),(1020,y+96),t,begin-.44,.78,hue)
            if t>begin:
                s=arrive(t,begin,.63)
                _show(c,item,1146,y+98,91,s)
                mark(c,t,begin+.15,1294,y+99,label,38,hue,148,'Bold')
                x,y1,w,h=project(roi)
                q=blend(t,begin,.88)
                target=(1410,y+96-346*roi[3]/roi[2]*.5,346,346*roi[3]/roi[2])
                dest=[mix(l,r,q) for l,r in zip((x,y1,w,h),target)]
                dest[1]-=62*sin(pi*q)
                _lens(c,im,roi,dest)
            mark(c,t,begin+.51,1438,y+203,ans,34,MUTED,685)
        line(c,(1081,505),(1794,505),HAIR,3,arrive(t,3.94,.68))
        c.restore()
    else:
        mark(c,u,.01,1438,223,'为什么选了离线还能进服？',43,INK,779,'Bold')
        mark(c,u,.36,1438,295,'跳过微软登录，仍要连接服务器',34,TEAL,754,'Bold')
        a=arrive(u,.74,.59)
        if a>.001:
            group(c,a,y=21)
            img=loadpic('stills/shot-07-05.png')
            _lens(c,img,(79,428,1052,558),(1101,357,673,357))
            c.restore()
        l,y,w,h=project(offline)
        if u<4.44:
            _join(c,(l+w+9,y+.5*h),(1098,533),u,1.24,1.32,TEAL)
        mark(c,u,1.27,1438,785,'选一条有延迟数字的线路试试',32,MUTED,739,'Medium',1-blend(u,3.81,.28))
        mark(c,u,4.10,1438,785,'换电脑也沿用已绑定的原名',35,TEAL,715,'Bold')

def _reveal(c,src,dest,t,start,label,op=1,sz=47):
    if t<start or op<.001:return
    a=arrive(t,start,.23)*op
    q=blend(t,start,.79)
    x=mix(src[0],dest[0],q);y=mix(src[1],dest[1],q)-47*sin(pi*q)
    size=sz*(.7+.3*q)
    band(c,x,y,measure(label,size,'Bold')+48,84*(.8+.2*q),alpha(ICE,a))
    centered(c,label,x,y,size,INK,'Bold',500,a)

def _hidden(c,x,y,start,t,L=10,tone=TEAL):
    for n in range(L):
        a=arrive(t,start+n*.111,.23)
        if a:
            dot(c,x+26*(n-(L-1)/2),y+11*(1-a),8.5*a,alpha(tone,a))

def _gap(c,t,start,x,y):
    q=arrive(t,start,.32)
    if q>0:
        _unit(c,x-22,y+8,AMBER,44,q)
        centered(c,'空格',x,y+78,28,AMBER,'Bold',84,q)

def game_signin(p,c,fr):
    """Labels pulled from the exact /register or /login line. No secret ever drawn."""
    reg=p.k==(8,11)
    t,j,u,sec=prep(p,c,fr,'游戏聊天框',('密码输两遍' if reg else '密码输一遍',
                                   '两次必须一样' if reg else '核对开头和发送位置'))
    pivot=p.i.local[1]/60
    img=loadpic('stills/shot-08-'+('10' if reg else '12')+'.png')
    # Keep the real server text and its angle brackets in the upper register.
    lx,ly=82,173
    z=1.91
    _lens(c,img,(0,0,691,144),(lx,ly,z*691,z*144))
    def anchor(x):return lx+x*z,ly+38*z
    mark(c,t,.06,1630,213,'第一次注册' if reg else '以后登录',41,INK,392,'Bold')
    mark(c,t,.33,1630,288,'看到「请注册」' if reg else '看到「欢迎回来」',34,TEAL,385,'Bold')
    mark(c,t,.67,1630,352,'自己设本服密码' if reg else '输入之前设的密码',31,INK,385)
    mark(c,t,.91,1630,411,'只在游戏里输入',31,ROSE,385,'Bold')
    # The moving outline visits only the actual characters in the prompt.
    labels=((167,101,.13,1.81),(272,59,1.85,4.55),(335,96,4.57,7.11)) if reg else (
            (240,65,.13,1.86),(305,61,1.91,6.46))
    for a,b,lo,hi in labels:
        if lo<t<hi:
            px,py=anchor(a)
            _pin(c,px-4,py-24,z*b+7,48,t-lo,TEAL)
    # Lower sheet translates the prompt to typed words. Keep the visual spaces wide.
    paper.card(c,67,497,1786,349,25,white,arrive(t,.17,.54),1.1)
    cmd='/register' if reg else '/login'
    a=445 if reg else 654
    left=875 if reg else 1103
    y=614
    _reveal(c,anchor(213 if reg else 271),(a,y),t,.38,cmd)
    _gap(c,t,1.57,a+(208 if reg else 193),y)
    slots=[(left,299 if reg else 334,'<密码>',1.86,2.81)]
    if reg:
        slots.append((1338,383,'<确认密码>',4.52,5.31))
        _gap(c,t,4.24,1105,y)
    for m,(cx,source_x,text,at,fill) in enumerate(slots):
        _reveal(c,anchor(source_x),(cx,y),t,at,text,1-blend(t,fill-.14,.27),40)
        if t>=fill:
            a1=arrive(t,fill,.35)
            band(c,cx,y,337,76,alpha(SOFT,a1))
            _hidden(c,cx,y,fill+.06,t)
        mark(c,t,at+.38,cx,698,('新密码' if reg else '原来的密码') if not m else '再输一遍',31,TEAL,364,'Bold')
    mark(c,t,.90,960,785,'下方圆点用来遮住密码，不用输入圆点或尖括号',32,MUTED,1566,'Medium',1-blend(t,pivot-.43,.38))
    # Inspect the two masked entries pairwise, then make Enter the only active action.
    if reg:
        if u>=0 and j:
            for n in range(10):
                q=arrive(u,.36+n*.134,.36)
                if q:
                    for cx in (left,1338):
                        px=cx+26*(n-4.5)
                        line(c,(px-9,639),(px+9,639),TEAL,5,q)
            mark(c,u,.09,956,788,'两次输入要完全相同，连大小写也要一样',35,TEAL,1363,'Bold',1-blend(u,3.1,.34))
            mark(c,u,3.5,956,788,'核对后按回车。不要把注册指令发到群里',35,ROSE,1573,'Bold')
    elif j:
        width=measure(cmd,47,'Bold')
        if u<3.4:_pin(c,a-width/2-10,y-32,36,66,u,AMBER)
        mark(c,u,.02,958,783,'最前面有英文斜杠  /  吗？',37,AMBER,1396,'Bold',1-blend(u,3.09,.34))
        mark(c,u,3.5,958,783,'还在游戏里的聊天框，核对后再按回车',37,TEAL,1495,'Bold')
    if j:
        q=arrive(u,3.75,.42)
        if q>0:
            down=blend(u,4.97,.22)*(1-blend(u,5.40,.24))
            xx=1680 if reg else 1491
            band(c,xx,624,167,88,alpha(0xFFB8D5D3,q))
            band(c,xx,608+14*down,167,86,alpha(TEAL,q))
            centered(c,'回车',xx,608+14*down,36,white,'Bold',159,q)
