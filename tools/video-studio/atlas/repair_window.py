"""Frame-accurate download examples. Build on the user's existing footage and captures.
The changing editorial focus is independent of the original cursor. No pointer is drawn here.
"""
from repair_origins import SCENES,CUES,FRAMES
from review_motion import *
from field_cinema import source,outline,rc,ss,clip
from atlas_stage import root,writer,run,duration,surface
from pathlib import Path
from bisect import bisect_right
from functools import lru_cache
from hashlib import sha256
import cv2,numpy as np,os,sys,time,json,math
import reel_room as lake

RET=Path(os.environ['RET'])
KEPT=RET/'acquire'/'lookup'
BASE=root()/'01A'/'sources'
GUI=Path(os.environ['GUI'])
IMAGES={'hao':GUI/'win-safety/observations/hz-1798584673.png','offer':GUI/'win-safety/review-protection01.png'}
def locate(scene):
    s=scene.media
    if scene.frame:
        return (RET/'acquire'/'raw' if s=='7zip' else RET/'take-reel')/(s+'.mp4')
    return IMAGES.get(s,KEPT/s)
BLOCKS={s.sid:tuple(e for e in CUES if e.scene.sid==s.sid) for s in SCENES}
def marks(sid):
    return [x.start-BLOCKS[sid][0].start for x in BLOCKS[sid]]
def bounded(k,lo,hi):return max(lo,min(hi,k))
def within(scene,t):
    k=bisect_right(marks(scene.sid),round(t*60))-1
    e=BLOCKS[scene.sid][max(0,k)]
    return e,t-(e.start-BLOCKS[scene.sid][0].start)/60
# All coordinates are from decoded originals, never from the size of a player window.
# Frame clock per take. Where one action is paused the very next frame resumes it.
FRAMES_AT={
    'place':[(0,316),(6.3,430),(13,555),(19.4,665)],
    'saved':[(0,158),(6,337),(11.5,474),(16.36,502),(17.4,503),(20.75,548),(24.62,656),(25.3,673)],
    'folder':[(0,0),(5.1,120),(7.3,142),(11.48,178),(11.52,179),(13.4,222),(19.0,290),(19.5,294),(23.1,341),(25.6,341)],
    'two':[(0,485),(6.9,568),(7.04,571),(13,634),(14.9,634)],
    'seven':[(0,0),(4.4,205),(6.22,306),(8.4,415),(15.2,595),(20.18,798)]
}
def sample(s,t):
    lo,hi,rate=s.frame
    data=FRAMES_AT[s.sid]
    return bounded(int(np.interp(t,*zip(*data))+.5),lo,hi-1)
def srcpic(s,t):
    if s.frame:return source(str(locate(s)))(sample(s,t))
    return loadpic(str(locate(s)))
def sectiontext(s):
    j=SCENES.index(s)
    if j<2:return 0,'从哪里来'
    if j<9:return 1,'找对网站'
    if j<13:return 2,'下载按钮'
    if j<15:return 3,'找到文件'
    if j<18:return 4,'安装选项'
    return 5,'点过以后'
def approach(a,b,q):return tuple(mix(x,y,q) for x,y in zip(a,b))
def fit(src,screen,gutter=0):
    x,y,w,h=screen;x+=gutter;y+=gutter;w-=2*gutter;h-=2*gutter
    s=min(w/src[2],h/src[3]);l=src[2]*s;k=src[3]*s
    return (x+(w-l)/2,y+(h-k)/2,l,k)
def shade(c,area,color,v):
    x,y,w,h=area
    box(c,x,y,w,h,9,alpha(color,v))
def mapped(screen,src,r):
    x,y,w,h=screen;u,v,sw,sh=src
    return (x+(r[0]-u)*w/sw,y+(r[1]-v)*h/sh,r[2]*w/sw,r[3]*h/sh)
def ramp(sid,t):
    # Pan smoothly across an intact spatial layout, with time to read each detail.
    points=CAM[sid];r=points[0][1]
    for tm,dst,span in points[1:]:
        if tm>t:break
        r=approach(r,dst,blend(t,tm,span))
    return r
CAM={
  'place':[(0,(36,21,1300,323),0),(.75,(124,22,650,173),1.44),(6.2,(45,47,775,199),1.45),(12.61,(590,118,685,187),1.97)],
  'search':[(0,(779,437,458,263),0),(.72,(792,492,360,202),1.84),(7.2,(797,511,250,137),1.42),(14.57,(797,545,281,156),1.55)],
  'counterfeit':[(0,(319,139,1315,417),0),(.79,(351,199,562,308),2.06)],
  'rar':[(0,(443,106,1032,498),0),(.72,(449,116,721,387),1.82)],
  'guard':[(0,(210,162,1150,465),0),(.7,(240,209,1094,318),1.9)],
  'emulator':[(0,(227,192,1092,437),0),(.72,(239,218,768,352),1.85)],
  'speed':[(0,(665,259,506,291),0),(.55,(831,292,326,245),1.41),(6.39,(894,397,242,128),1.44)],
  'extra':[(0,(445,149,593,405),0),(.72,(456,178,577,342),1.58),(7.08,(806,184,230,339),1.99)],
  'secure':[(0,(333,201,877,509),0),(.93,(332,454,583,263),1.78),(6.9,(556,543,286,158),1.6),(14.83,(341,548,524,155),1.53)],
  'seven':[(0,(0,0,1130,582),0),(.62,(0,44,789,370),1.42),(4.65,(0,0,1107,533),1.45),(6.94,(222,52,747,359),1.46),(13.48,(235,67,610,299),1.61)],
  'saved':[(0,(449,193,1021,620),0),(.64,(620,223,838,404),1.56),(5.94,(647,260,707,194),1.52),(11.08,(626,226,574,192),1.36),(17.69,(873,309,435,120),1.61)],
  'folder':[(0,(445,193,1026,566),0),(1.68,(1085,216,386,208),2.53),(6.8,(1211,289,260,139),1.62),(11.11,(428,209,1043,516),1.54),(13.54,(477,236,806,262),1.65),(19.26,(546,310,429,249),1.67)],
  'choice':[(0,(660,330,600,380),0),(1.47,(691,466,565,243),1.6),(6.27,(746,516,452,194),1.36),(13.01,(707,493,501,217),1.39)],
  'assoc':[(0,(660,257,600,520),0),(.83,(660,479,600,277),1.78),(6.55,(660,568,371,131),1.5),(13.23,(804,565,342,129),1.55)],
  'two':[(0,(42,94,711,196),0),(.85,(42,95,711,132),1.53),(6.87,(42,94,711,196),.77),(8.44,(42,119,414,167),1.62)],
}
def tint(e):return {'alert':WARM,'ask':OCEAN,'rar':OCEAN,'typo':WARM,'report':PLUM}.get(e.tag,JADE)
def paint_img(c,s,e,t,a,zone,hot,show=True):
    key=s.sid;img=srcpic(s,t);r=ramp(key,t);d=fit(r,zone)
    # Draw the source and its on-screen annotation in the same coordinate space.
    # The one historical phishing host is fully obscured; only its result title is needed.
    c.save();rc(c,*d,15)
    pic(c,img,*d,1,r)
    if key=='search':
        mask=(804,531,143,27)
        m=mapped(d,r,mask)
        shade(c,m,0xff183244,1)
        write(c,'仿冒   codexcli[.]net',m[0]+.5*m[2],m[1]+.69*m[3],min(39,m[3]*.63),white,'Bold',m[2]-16,1,'c')
    c.restore()
    target=e.target
    if key=='search' and e.index==1:target=(804,531,143,27)
    if key=='folder' and e.index==0 and sample(s,t)>115:target=(1353,335,40,40)
    if key=='seven' and e.index==0:hot*=1-blend(a,4.25,.32)
    if key=='folder' and e.index==1:hot*=1-blend(a,3.88,.32)
    if key=='saved' and e.index==3:
        dx=46*blend(t,20.65,.2)
        target=(1086+dx,369,65,21)
        hot*=.97-.93*(1-blend(abs(t-20.75),0,.22))
    if key=='saved' and e.index==1:hot*=1-blend(a,4.67,.5)
    if t>.04 and show:outline(c,d,r,target,hot,tint(e))
def bed(c,s,t):
    mat.bed(c,3,min(4.,1.7+t))
    # A moving camera in the player's town is used behind the explanation.
    if s.media not in ('coast',):
        lake.backdrop(c,.81+t*.44,32*math.sin(t*.23),key=['01A','01B','07','12A','03','01C'][sectiontext(s)[0]])
def heading(c,s,e,t):
    num,segment=sectiontext(s)
    op=arrive(t,-.28,.6)
    shot='原理示意' if s.media in ('coast','address') else '操作实拍' if s.frame else '界面示例' if s.media in IMAGES else '网页取景' if s.sid in ('secure','rar') else '通报节选'
    # Preserve 01A's card, typography, and focus colours throughout the inset.
    pic(c,mat.header_image(3,segment,s.section,'','',shot,number='01A'),0,-7*(1-op),1920,134,op)
    j0=BLOCKS[s.sid][0].start
    parts=['从哪里来','找对网站','下载按钮','找到文件','安装选项','点过以后']
    box(c,58,769,1804,68,22,0xfff9fcfd)
    x=194
    for idx,z in enumerate(parts):
        shade0=mat.pair(white,JADE,.14 if idx==num else .025)
        w=204
        if idx==num:
            box(c,x-w/2,775,w,57,28,shade0,alpha(JADE,.28),2)
        write(c,z,x,814,34,JADE if idx==num else TEXT,'Bold' if idx==num else 'Medium',186,op,'c')
        if idx<5:
            line(c,(x+118,803),(x+182,803),alpha(JADE,.56 if idx<num else .23),4)
        x+=305
    x=72+1773*((j0+t*60)/FRAMES)
    line(c,(72,864),(1848,864),alpha(white,.82),7)
    line(c,(72,864),(x,864),JADE,5)
    c.save();c.translate(x,870);c.scale(.7,.7)
    lake.parcel(c,0,0,t+SCENES.index(s)*.3,op)
    c.restore()
def subtitle(c,e,a):
    rows=e.line.split('\n')
    assert len(rows)==2
    q=arrive(a,-.03,.37)*(1-blend(a,e.length/60-.17,.17))
    w=min(1764,max(1182,114+max(measure(x,46,'Medium') for x in rows)))
    layer(c,960,968,q,19)
    paper(c,-w*.5,-76,w,152,q,white,23)
    box(c,-w/2+27,-51,6,102,3,alpha(tint(e),q))
    for n,line0 in enumerate(rows):
        write(c,line0,9,-13+59*n,46,DEEP,'Medium',w-101,q,'c')
    end(c)
def mark(c,e,a,w=626,wide=False):
    t=tint(e);src=e.scene; key=src.sid
    box(c,0,0,w,534,29,white)
    label(c,'看一眼' if e.tag in ('ask','report') else '停一下' if e.tag in ('alert','typo') else '确认一下',134,72,197,t,1,34)
    line(c,(36,224),(w-36,224),0xffdce8ea,2)
    u=arrive(a,-.08,.55);v=arrive(a,.3,.57)
    write(c,e.title,39,169+(1-u)*21,50,DEEP,'Bold',w-78,u)
    write(c,e.hint,39,304+(1-v)*19,39,t,'Bold',w-78,v)
    # One continuous device screen, with notes outside its bounds.
    note0={
       'place':('先找到地址栏','设为默认是另一个选择','用熟悉的官网入口'),
       'search':('旧搜索结果，仅看例子','网址里的点已隔开，请勿访问','通过已知官网核对文档'),
       'speed':('颜色不说明来源','下载器是另一个程序'),
       'secure':('再读一行小字','多一步，先看自己需不需要','找原发布者的地址'),
       'extra':('右侧的列表也要看','留意每个图标旁的小勾'),
       'seven':('等待下载表加载','不用急着点第一行','先找到正确的一行'),
       'saved':('盯住同一行文件','加速是可选服务','ZIP 已下载完成','不用跟着推广再装工具'),
       'folder':('停在图标上等提示','看清提示，再单击','打开的是文件夹','这是 Windows 自带的功能'),
       'choice':('看上一个任务有没有完成','蓝色按钮也可能是推广','没有需求就到这里为止'),
       'assoc':('有些选项已打勾','文件本身并没有变','只选自己确实需要的功能'),
       'two':('要保留原设置就别点确认','不用把两项一起同意'),
       'guard':('别用弹窗里的安装链接',),
       'emulator':('不要为安装关闭安全防护',)
    }
    if key in ('counterfeit','rar'):
        z=arrive(a,1.3,.68);b=arrive(a,3.45,.76)
        left,right=('7-zip','.org') if key=='counterfeit' else ('win-rar.co','m')
        wd=measure(left,56,'Bold');wt=measure(right,56,'Bold')
        write(c,left,45,400,56,DEEP,'Bold',None,z)
        write(c,right,45+wd,400,56,mat.pair(DEEP,JADE,b),'Bold',None,z)
        line(c,(46+wd,416),(45+wd+wt,416),JADE,5,b)
        if key=='counterfeit':
            w0=measure('7',56,'Bold')
            line(c,(46+w0,416),(46+w0+measure('-',56,'Bold'),416),JADE,5,b)
        write(c,'这是核对用的项目域名',42,486,33,TEXT,'Medium',w-84,z)
    elif key in note0:
        r=arrive(a,1.77,.67)
        shade(c,(34,365,w-68,109),mat.pair(t,white,.921),r)
        write(c,note0[key][e.index],w/2,433+(1-r)*12,37,DEEP,'Medium',w-92,r,'c')
def mainpanel(c,s,e,t,a):
    u=arrive(t,-.08,.57)
    layer(c,638,451,u,31,.972)
    paper(c,-579,-303,1158,606,u,white,25)
    if u>.01:
        layer(c,0,0,u,0,1)
        op=arrive(a,.61,.52)*(1-blend(a,e.length/60-.49,.45))
        if s.sid=='place':op*=blend(t,1.13,.44)
        if s.sid=='saved' and e.index==2:op*=blend(t,12.47,.4)
        if s.sid=='folder' and e.index==3:op*=blend(t,19.85,.47)
        paint_img(c,s,e,t,a,(-556,-282,1112,559),op)
        end(c)
    end(c)
    v=arrive(t,.02,.53)
    layer(c,1557,451,v,21,.976)
    paper(c,-308,-303,616,606,v,white,29)
    if v>.05:
        c.save();c.translate(-308,-303)
        mark(c,e,a,616)
        line(c,(36,512),(580,512),0xffdfebed,2)
        write(c,s.origin,36,566,31,TEXT,'Medium',540,v)
        c.restore()
    end(c)

def coast(c,s,e,t,a):
    intro=s.sid=='invite'
    key='1120-sea-walk' if intro else '0-sea-mid'
    v=lake.reel(key)
    start=BLOCKS[s.sid][0].start
    frame=bounded(round((t/s.length*60)*(v.count-2)),0,v.count-2)
    Im=lake.widescreen(key,frame)
    # The path through the player's town is independent of the text motion.
    paper(c,60,146,1800,609,1,white,27)
    c.save();rc(c,76,162,1768,577,20)
    h=1015;x=960-(h*16/9)*.5
    pic(c,Im,x,446-h*.49,h*16/9,h)
    c.drawRect(R(76,162,1768,577),grad(76,150,1600,150,0xc70a2834,0x8b112e3b,0x17162c42,0x00162c42))
    c.restore()
    tx0='MC 服务器  /  真实案例' if intro else '先按自己的情况判断'
    tone=(WARM if e.tag=='alert' else JADE)
    q=arrive(t,.12,.64)
    label(c,tx0,343,237,412,JADE,q,33,0xfff0fcfb)
    y=376
    u=arrive(a,-.085,.58)
    write(c,e.title,139,y+24*(1-u),74,white,'Bold',1180,u)
    z=arrive(a,.43,.59)
    write(c,e.hint,143,463+20*(1-z),46,white,'Medium',1006,z)
    if intro:
        steps=['收到私信 ZIP','暂缓导入','回到熟悉的官网']
    else:steps=['还没运行','出现风险警告','确认是不用的工具']
    for k,r in enumerate(steps):
        x=393+k*565
        level=arrive(t,.13+k*.17,.62)
        if k==e.index:level*=.93+.07*arrive(a,.0,.6)
        accent=tone if k==e.index else TEXT
        layer(c,x,595,level,46,.946)
        paper(c,-259,-52,518,104,level,white if k!=e.index else mat.pair(tone,white,.897),21)
        label(c,str(k+1),-201,0,62,accent,level,33,mat.pair(accent,white,.79))
        write(c,r,-143,15,39,accent,'Bold',375,level)
        if k==e.index:line(c,(-230,42),(230,42),accent,5,blend(a,.11,.66))
        end(c)
    tag=s.origin if intro else '以下拆解多装的普通软件，不靠卸载代替安全处置'
    w=min(1270,max(710,measure(tag,30)+70))
    box(c,119,667,w,56,16,0xdc163d4a)
    write(c,tag,145,705,30,white,'Medium',w-54,1)
def domain(c,s,e,t,a):
    q=arrive(t,-.09,.6)
    layer(c,960,452,q,38,.961)
    paper(c,-900,-306,1800,612,q)
    write(c,'把一条网址拆成三段',-822,-222,43,DEEP,'Bold',860,q)
    write(c,'7-Zip 项目页  ·  地址拆解示意',795,-224,34,TEXT,'Medium',670,q,'r')
    pieces=['https://','www.7-zip.org','/download.html']
    words=['连接方式','网站域名','站内路径']
    focus=[1,2,1][e.index]
    sz=77
    w=[measure(z,sz,'Bold') for z in pieces]
    x=-sum(w)*.5
    for idx,word in enumerate(pieces):
        d=arrive(t,.29+.24*idx,.66)
        g=arrive(a,.36,.6) if focus==idx else 0
        tone=mat.pair(TEXT,JADE if focus==1 else OCEAN,g)
        if g:box(c,x-3,-124,w[idx]+6,113,14,alpha(mat.pair(tone,white,.91),g))
        write(c,word,x,-43+28*(1-d),sz,tone,'Bold',None,d)
        line(c,(x+6,-9),(x+w[idx]-6,-9),alpha(tone,d),7 if g else 3,d)
        tx0=x+w[idx]/2
        line(c,(tx0,2),(tx0,38),alpha(tone,d),3,d)
        write(c,words[idx],tx0,92+(1-d)*24,38,tone,'Bold',w[idx]-8,d,'c')
        if idx==1 and e.index==2:
            for k,(pre,chunk) in enumerate((('www.7','-'),('www.7-zip','.org'))):
                xx=x+measure(pre,sz,'Bold');u=arrive(a,.76+k*1.54,.47)
                box(c,xx-2,-125,measure(chunk,sz,'Bold')+4,118,14,None,alpha(WARM,u),6)
        x+=w[idx]
    q1=arrive(a,1.21,.57)
    label(c,e.title,-513,215,568,JADE,q1,38)
    write(c,e.hint,-125,229+16*(1-q1),41,DEEP,'Medium',906,q1)
    end(c)
def technical(c,s,e,t,a):
    # Tools actually named in the incident report. No screenshot of shell commands.
    first=e.index==0
    r=arrive(a,-.09,.62)
    paper(c,60,147,1800,608,1)
    if first:
        im=srcpic(s,t)
        tr=(555,162,785,360)
        rect=fit(tr,(93,176,758,417)); c.save();rc(c,*rect,17);pic(c,im,*rect,1,tr);c.restore()
        write(c,'Push Security  ·  2026.12',111,657,33,TEXT,'Medium',706,r)
        rows=['Claude Code','Codex CLI','Gemini CLI','Qwen Code','OpenCode','OpenClaw','Hermes Agent','Ollama','Node.js','Chocolatey','Cyberduck','Joplin']
        write(c,'同一次调查涉及的 12 种工具',898,235,47,DEEP,'Bold',895,r)
        for j,title in enumerate(rows):
            u=arrive(t,.29+j*.235,.59)
            x=1053+(j%3)*300;y=328+j//3*103
            layer(c,x,y,u,32,.94)
            label(c,title,0,0,281,JADE if j!=1 else WARM,u,34)
            end(c)
        write(c,'仿冒者借用了这些名称，项目本身仍有正常入口。',896,703,32,TEXT,'Medium',886,arrive(t,3.62,.63))
    else:
        write(c,'用 PowerToys 的项目地址做个练习',145,248,47,DEEP,'Bold',1414,r)
        x=166;parts=['github.com/','microsoft/','PowerToys']
        for k,chunk in enumerate(parts):
            u=arrive(a,.28+.69*k,.62)
            w=measure(chunk,84,'Bold')
            tone=[TEXT,OCEAN,JADE][k]
            write(c,chunk,x,416+(1-u)*34,84,tone,'Bold',None,u)
            line(c,(x+2,448),(x+w-21,448),alpha(tone,u),6,u)
            write(c,['平台','发布组织','项目名'][k],x+w/2,529+18*(1-u),39,tone,'Bold',w-28,u,'c')
            x+=w
        write(c,'以项目方公布的仓库为准。组织名和项目名都要匹配。',145,670,43,TEXT,'Medium',1590,arrive(a,2.48,.71))
def image(c,s,j):
    t=j/60;e,a=within(s,t)
    bed(c,s,t)
    if s.media=='coast':coast(c,s,e,t,a)
    elif s.media=='address':domain(c,s,e,t,a)
    elif s.sid=='devs':technical(c,s,e,t,a)
    else:mainpanel(c,s,e,t,a)
    heading(c,s,e,t)
    subtitle(c,e,a)
    # A quick edge sweep between independent sources. No overlaid text morph.
    # A single recorded take has no internal transition.
    if t<.33:
        q=1-blend(t,0,.33)
        c.drawRect(R(0,129,1920*q,641),paint(alpha(0xffcbe9f1,.66*q)))
def preview(keys=(),dest=None,wd=430,cols=3,percent=.61):
    folder=RET/'origin-proof';folder.mkdir(exist_ok=True)
    keys=keys or tuple(s.sid for s in SCENES)
    b,ps,c=surface(); imgs=[]
    for sid in keys:
        for e in BLOCKS[sid]:
            j=e.start-BLOCKS[sid][0].start+round(percent*e.length)
            image(c,e.scene,j)
            fr=cv2.resize(b[:,:,:3],(wd,round(wd*9/16)),interpolation=cv2.INTER_AREA)
            imgs.append(fr)
    while len(imgs)%cols:imgs.append(fr*0)
    pix=np.vstack([np.hstack(imgs[i:i+cols]) for i in range(0,len(imgs),cols)])
    dest=dest or folder/('look-'+keys[0]+'.jpg')
    dest.write_bytes(cv2.imencode('.jpg',pix,[1,96])[1].tobytes())
    print(dest,flush=True)
def validate():
    for s in SCENES:
        if s.frame:
            v=source(str(locate(s))).v
            assert abs(s.frame[2]-v.get(5))<.01 and s.frame[1]<=round(v.get(7)),s.sid
            sampled=[sample(s,n/60) for n in range(s.length)]
            assert sampled[0]==s.frame[0] and sampled[-1]==s.frame[1]-1 and all(y-x in (0,1) for x,y in zip(sampled,sampled[1:])),(s.sid,sampled[-1],max(y-x for x,y in zip(sampled,sampled[1:])))
        if s.sid in CAM:
            for _,r,*rest in CAM[s.sid]:
                img=srcpic(s,.0)
                assert 0<=r[0]<r[0]+r[2]<=img.width() and 0<=r[1]<r[1]+r[3]<=img.height(),(s.sid,r)
        for e in BLOCKS[s.sid]:
            assert len(e.line.split('\n'))==2
            assert max(measure(row,44,'Medium') for row in e.line.split('\n'))<1638
    print(len(CUES),'captions',FRAMES,'frames; continuous source frames',flush=True)
def render_one(s,force=False):
    BASE.mkdir(parents=True,exist_ok=True)
    path=BASE/(s.sid+'.mp4')
    src=locate(s)
    # Cache the recipe and raw capture, so an edit can never silently reuse a stale take.
    spec=sha256((repr(s)+repr(CAM.get(s.sid))+repr(FRAMES_AT.get(s.sid))).encode())
    spec.update(Path(__file__).read_bytes())
    if s.media!='coast':spec.update(Path(lake.__file__).read_bytes())
    if src.is_file():spec.update(src.read_bytes())
    key=spec.hexdigest()
    info=path.with_suffix('.recipe')
    if not force and path.exists() and info.exists() and info.read_text()==key and duration(path)==s.length:return path
    tmp=path.with_suffix('.making.mp4')
    if tmp.exists():raise RuntimeError('Unfinished stage '+str(tmp))
    b,ps,c=surface()
    w=writer(tmp,3,'16','veryfast')
    t0=time.monotonic()
    try:
        for j in range(s.length):
            image(c,s,j)
            w.stdin.write(b.data)
    finally:
        w.stdin.close();code=w.wait()
    assert code==0 and duration(tmp)==s.length
    tmp.replace(path);info.write_text(key,encoding='ascii')
    print('01A',s.sid,s.length,round(time.monotonic()-t0,1),flush=True)
    return path
def render(dest):
    validate()
    paths=[render_one(s) for s in SCENES]
    seq=BASE/'list.ffconcat'
    seq.write_text('ffconcat version 1.0\n'+''.join("file '%s'\nduration %.10f\n"%(u.name,s.length/60) for s,u in zip(SCENES,paths)),encoding='ascii',newline='\n')
    tmp=dest.with_suffix('.joining.mp4')
    run('-f','concat','-safe','1','-auto_convert','0','-i',seq,'-map','0:v:0','-c','copy',tmp)
    assert duration(tmp)==FRAMES
    tmp.replace(dest)
if __name__=='__main__':
    if sys.argv[1]=='proof':preview(sys.argv[2:])
    if sys.argv[1]=='validate':validate()
    if sys.argv[1]=='build':
        for s in SCENES:
            if s.sid in sys.argv[2:] or len(sys.argv)==2:render_one(s)
    if sys.argv[1]=='join':
        render(root()/'01A'/'assembly'/'009222-origins.mp4')
