"""Illustrate the consequence of each choice, inside the real account/game captures.
Render one absolute clock per scene. No text, input or replacement widgets are
painted inside the recordings. Items are crops from the project's V44 footage.
"""
from math import sin, pi
from functools import lru_cache
from pen import (R, sk, pic, line, box, centered, tx, white, alpha, measure,
                 dot, curve, mix, loadpic, rgb)
from choreography import arrive, glide, group, words
import folio as paper
import cinema
from pc_story import _show
from reel_room import dissolve, reel

INK = 0xFF132F42
MUTED = 0xFF456277
TEAL = 0xFF007569
SOFT = 0xFFE1F4F0
BLUE = 0xFF245D99
AMBER = 0xFF98470C
ROSE = 0xFFA0322D
ICE = 0xFFF0F6F9
HAIR = 0xFFDCE7ED
TARGET = frozenset(('02','02B','03','04','06','07'))

def blend(t, at, span=.56):
    return glide((t-at)/span)

def inside(c,r,rad=22):
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(*r),rad,rad),True)

def mark(c,t,a,x,y,s,size=34,tone=INK,limit=760,weight='Medium',op=1):
    if op>0:words(c,centered,t,s,x,y,size,tone,weight,limit,wait=a,op=op,lift=13)

def band(c,x,y,w,h,inner):
    box(c,x-w/2,y-h/2,w,h,min(h/2,19),inner)

def prep(p,c,fr,label,notes=None):
    i=p.i
    j,u,sec=cinema.where(i,fr)
    t=fr/60
    paper.bed(c,i.ch,t)
    paper.head(c,i,i.heading,(notes or i.keys)[j],i.role,label,t,0,fr/i.frames)
    return t,j,u,sec

def _pin(c,x,y,w,h,t,hue=TEAL):
    q=arrive(t,0,.47)
    if q:
        box(c,x-2,y-2,w+4,h+4,14,None,alpha(white,q),10,q)
        box(c,x-2,y-2,w+4,h+4,14,None,alpha(hue,q),5.5,q)

def _harbor(c,t,r):
    """The eye follows a short trip through the server, sourced from one take."""
    label='street-wide'
    take=reel(label)
    fps=min(take.fps,(take.count-2)/8.4)
    im=dissolve(label,max(0,t)*fps)
    x,y,w,h=r
    z=max(w/im.width(),h/im.height())
    iw,ih=im.width()*z,im.height()*z
    inside(c,r,22)
    pic(c,im,x+(w-iw)/2,y+(h-ih)/2,iw,ih)
    c.restore()

def _account(p,c,t,offset):
    from interlude import names
    from sequences import script_view
    src=script_view(p,names(p)[0].view)
    scene=cinema.movie(p,src,t)
    w,h=scene.width(),scene.height()
    frame=(66-offset,153,830,695)
    home=cinema.aspect(w,h,frame)
    focus=cinema.camera(w,h,src.rect,src.lens,frame,2.94)
    move=blend(t,.42,1.52)
    pose=cinema.blendpose(home,focus,move)
    cinema.picture(c,scene,pose,w,h,frame)
    r=cinema.place(pose,src.rect)
    a=arrive(t,1.23,.52)
    if a and cinema.inside(r,frame):
        cinema.atom(c,*r,t-1.23,a,TEAL)
    return r

def _plate(c,x,y,name,op=1,sc=1.):
    if op<.001:return
    c.save();c.translate(x,y);c.scale(sc,sc)
    band(c,0,0,512,107,alpha(white,op))
    _show(c,'name',-196,0,74,op)
    centered(c,name,38,0,52,INK,'Bold',385,op)
    c.restore()

def _public(p,c,t,account,ref):
    # Show the same name moving out of the launcher and into view of other players.
    x=1403
    mark(c,t,.04,x,223,'在这里选的名字谁能看到？',45,INK,758,'Bold')
    mark(c,t,.30,x,292,'用一个网名试试看',32,MUTED)
    ext=arrive(t,.25,.7)
    r=(998,355+(1-ext)*32,810,433)
    if ext:
        group(c,ext);_harbor(c,t,r);c.restore()
    a,b,w,h=account
    u=blend(t,1.84,1.42)
    if t>1.84:
        # The example is a label, outside the UI, never a fabricated logged-in state.
        px=mix(a+w+35,x,u);py=mix(b+h/2,501,u)-89*sin(pi*u)
        _plate(c,px,py,ref,arrive(t,1.84,.45),.52+.48*u)
    q=arrive(t,3.81,.62)
    if q>0:
        group(c,q,y=24)
        band(c,x,660,728,143,0xF0123043)
        tx(c,'聊天举例',1081,634,29,0xFFBAE9ED,'Medium')
        msg='大家好，我上线了！'
        tx(c,ref,1080,693,38,white,'Bold','l',297)
        ww=min(297,measure(ref,38,'Bold'))
        tx(c,msg[:max(0,int((t-4.20)*5.4))],1105+ww,693,37,white,'Regular','l',581-ww)
        c.restore()
    keep=blend(t,5.69,.34)
    if keep>0:
        # Text changes at a clear cut. Do not blend two strings at the same point.
        box(c,1035,254,736,78,17,white)
        mark(c,t,5.70,x,292,'其他玩家也能看到，别用真实姓名',34,AMBER,709,'Bold')

def _spelling(c,t,ref):
    """Assemble a name. Fix the space in place before counting characters."""
    x=960
    mark(c,t,.04,x,243,'名字里留了空格，怎么办？',47,INK,1370,'Bold',1-blend(t,2.26,.29))
    mark(c,t,2.56,x,243,'去掉空格，把两部分连起来' if '_' not in ref else '用下划线把两部分连起来',47,INK,1370,'Bold')
    # One cell for one character. Show an illegal blank before inserting '_'.
    join='_' not in ref
    pad=4 if ref=='DemoPilot' else 9 if join else ref.index('_')
    n=len(ref);stride=91
    top=x-(n-1)*stride/2
    replacement=blend(t,2.67,.58)
    if join:top-=stride*.5*(1-replacement)
    legible=blend(t,4.15,.54)
    cut=arrive(t,.09,.56)
    if cut>0:
        _show(c,'name',top-146,422+23*(1-cut),112,cut)
    for q,char in enumerate(ref):
        a=arrive(t,.29+.083*q,.39)
        if a<=0:continue
        px=top+stride*q;py=425+36*(1-a)
        if join and q>=pad:
            if q==pad and replacement<1:
                band(c,px,py,82*(1-replacement),112,alpha(0xFFFFE7D0,a*(1-replacement)))
                line(c,(px-22,py+11),(px+22,py+11),alpha(AMBER,a*(1-replacement)),4)
                for sign in (-1,1):
                    line(c,(px+22*sign,py+11),(px+22*sign,py-1),alpha(AMBER,a*(1-replacement)),4)
            px+=stride*(1-replacement)
        if q==pad and not join:
            tone=rgb(AMBER,TEAL,replacement)
            fill=rgb(0xFFFFE7D0,SOFT,replacement)
        else:
            tone=INK;fill=ICE
        band(c,px,py,82,112,alpha(fill,a))
        if q!=pad or join:
            centered(c,char,px,py,60,tone,'Bold',73,a)
        elif replacement>.001:
            centered(c,'_',px,py-15*(1-replacement),60,TEAL,'Bold',73,replacement)
        else:
            line(c,(px-22,py+11),(px+22,py+11),alpha(AMBER,a),4)
            for sign in (-1,1):
                line(c,(px+22*sign,py+11),(px+22*sign,py-1),alpha(AMBER,a),4)
        if legible:
            centered(c,str(q+1),px,525,28,MUTED,'Medium',64,arrive(t,4.15+.082*q,.37))
    x0=top+stride*pad
    l=arrive(t,1.19,.36)*(1-blend(t,3.8,.29))
    if l>0:
        band(c,x0,557,253,61,alpha(0xFFFEF1DE if replacement<.5 else SOFT,l))
        centered(c,'这里有空格' if replacement<.5 else ('合在一起' if join else '换成下划线'),x0,557,33,AMBER if replacement<.5 else TEAL,'Bold',221,l)
    line(c,(400,594),(1520,594),HAIR,4,cut)
    mark(c,t,.7,x,661,'英文字母、数字和下划线都可以用',38,TEAL,1230,'Bold')
    mark(c,t,1.12,x,752,'中文和表情也留在聊天里用',31,MUTED,1180,'Medium',1-blend(t,4.72,.38))
    mark(c,t,5.12,x,752,'这里一共 '+str(n)+' 个字符，建议用 3 到 16 个',35,BLUE,1180,'Medium')

def _return(c,t,ref):
    # A wrong character, then an exact match. Do not imply it is safe to rename the original account.
    x=1403
    mark(c,t,.10,x,219,'换设备了，先对一遍原名',44,INK,760,'Bold')
    mark(c,t,.37,x,300,'以前绑定的玩家名',32,MUTED)
    ok=blend(t,2.42,.42)
    pos=x-(len(ref)-1)*26
    mark(c,t,.9,x,503,'这次选中的账号',32,MUTED)
    for q,ch in enumerate(ref):
        p=pos+q*52
        a=arrive(t,.21+.041*q,.39)
        b=arrive(t,.93+.041*q,.39)
        if q==0:
            band(c,p,381,51,84,alpha(SOFT,a))
            band(c,p,580,51,84,alpha(rgb(0xFFFFE7D0,SOFT,ok),b))
        centered(c,ch,p,381+12*(1-a),52,TEAL if not q else INK,'Bold',49,a)
        if q==0:
            if ok<.5:centered(c,ch.lower(),p,580+26*ok,52,ROSE,'Bold',49,b*(1-2*ok))
            else:centered(c,ch,p,580-26*(1-ok),52,TEAL,'Bold',49,b*(2*ok-1))
        else:centered(c,ch,p,580+12*(1-b),52,INK,'Bold',49,b)
        if ok>0:line(c,(p-15,634),(p+15,634),TEAL,5,arrive(t,2.73+q*.067,.32))
    mark(c,t,1.1,x,714,'开头的大小写不同，先核对',36,AMBER,730,'Bold',1-blend(t,2.45,.37))
    mark(c,t,2.9,x,711,'现在连大小写都一样了',37,TEAL,730,'Bold')
    mark(c,t,4.48,x,783,'微软账号请核对 Java 版玩家名',33,MUTED,738)

def _identity(p,c,fr):
    i=p.i
    t,j,u,span=prep(p,c,fr,'取名示例',('名字会公开显示','先试一个网名','老玩家请核对原名'))
    ref={'06':'MotiquiesQA','07':'DemoPilot'}.get(i.episode,'HarborFox_7')
    t1=i.local[1]/60;t2=i.local[2]/60
    slide=blend(t,t1-.30,.62)
    end=blend(t,t2-.31,.62)
    expand=slide*(1-end)
    if slide<1 or end>0:
        account=_account(p,c,t,994*expand)
    x=960-899*expand
    paper.card(c,x,151,888+912*expand,699,29,white,arrive(t,0,.42),1.1)
    # A sliding aperture reveals the next shot. Never double-expose the two texts.
    cut1=mix(1862,58,slide)
    cut2=mix(1862,58,end)
    def show(l,r,dx,callback,*args):
        if r<=l:return
        c.save()
        c.clipRect(R(l,149,r-l,702))
        c.translate(dx,0)
        callback(*args)
        c.restore()
    if slide<1:
        show(-12,cut1,-345*slide,_public,p,c,t,account,ref)
    if slide>0 and end<1:
        inside(c,(x,151,888+912*expand,699),29)
        show(cut1,cut2,440*(1-slide)-550*end,_spelling,c,t-t1+.79,ref)
        c.restore()
    if end>0:
        inside(c,(x,151,888+912*expand,699),29)
        show(cut2,1862,295*(1-end),_return,c,t-t2+.69,ref)
        c.restore()
    for progress,r in ((slide,cut1),(end,cut2)):
        if 0<progress<1 and x+5<r<1844:
            line(c,(r,185),(r,809),alpha(TEAL,.45*sin(pi*progress)),4)

def _binding(p,c,fr):
    import concept_binding as talk
    if p.k==(7,3):return talk.two_names(p,c,fr)
    if p.k==(8,3):return talk.binding(p,c,fr)
    return talk.game_signin(p,c,fr)

_CONCEPTS = {('07',(8,n)):_binding for n in (3,11,13)}
_CONCEPTS[('07',(7,3))]=_binding
def draw(pl,b,c,fr):
    k=getattr(pl.i,'episode','')
    fn=_identity if k in TARGET and pl.k==(4,22) else _CONCEPTS.get((k,pl.k))
    if fn is None:return False
    from director import subtitle
    c.save()
    try:fn(pl,c,fr)
    finally:c.restore()
    subtitle(c,pl.i,fr,False)
    return True
