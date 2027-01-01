"""Shared starting point: the desk shot becomes the PC route; all screens use supplied footage."""
import quiet,sys,cv2,numpy as np,os,json,subprocess,shutil
from pathlib import Path
import overture as o
from trail_plan import select
from route_motion import *
from atlas_stage import out,root,writer,run,duration
from shore import Rush,native
from render import expose
from log_walk import meta,dump
from trail_map import heading
import folio as mat,trail_credits as tc
from tempfile import TemporaryDirectory
SECS=o.SLOTS
PALE=0xfff3fafb
PLUM=0xff653b74

def prep():
    f=select('00')
    o.CLIPS[1]=('从哪一集开始','按经验和设备选','熟悉 MC、首次来本服，跳过 01 至 06 直接看 07。已在本服玩过，从 10 开始。')
    o.CLIPS[2]=('只选一种安装方式','按你的设备选','电脑新手选 02。已有 PCL2 看 03，已有 HMCL 看 04。安卓手机看 06。')
    o.CLIPS[3]=('第一次来本服','新玩家看 07','首次来本服，从 07 了解线路、绑定和登录。进服后看 08 学操作，想调画面再看 09。')
    o.CLIPS[4]=('老玩家回到原来的游戏','按需看 10','已绑定的老玩家跳过 07，用原账号启动。更新失败看 10A，换了实例看 10B。')
    o.CLIPS[5]=('遇到问题再来这里','查找问题','按暂停，找和自己情况最像的一项。顺利装好的朋友，可以直接去玩。')
    o.RETURN_STEP=('10','先开原实例','更新后直接进服')
    o.RETURN_RETRY=('10A','自动更新失败','先看提示，再重试')
    o.RETURN_IMPORT=('10B','另装了新实例','导入资料后再清理')
    o.DESKTOP_RANGE='03 / 04'
    o.DESKTOP_APPS='PCL2   或   HMCL'
    return f

def preview(c,im,x,y,w,h,r=18,op=1.):cover(c,im,x,y,w,h,r,op)

def joinmap(c,t,L,feeds,images):
    # An uninterrupted camera move: the last harbour frame is placed on its own sheet.
    end=ss(t,L-1.21,1.21)
    start=1-ss(t,-.005,1.19)
    opacity=1-ss(t,L-1.15,.7)
    sea(c,t)
    c.saveLayerAlpha(None,round(255*opacity))
    heading(c,t-.12,'从哪一集开始','熟悉 MC，初来本服？看 07')
    # Bring experienced players straight down onto the join card.
    direct=ss(t,1.9,.78)
    if direct>.001:
        p=sk.Path().moveTo(1658,168).cubicTo(1658,270,1271,198,1271,342)
        stroke(c,p,alpha(white,.97),16)
        stroke(c,p,alpha(SEA,.79),6.5,direct)
        if direct<.997:
            v=sk.PathMeasure(p,False).getPosTan(direct*sk.PathMeasure(p,False).getLength())[0]
            dot(c,v.x(),v.y(),8,white,SEA,4)
    if t>2.41:
        a=soft(t,2.41,.34)
        tx(c,'跳过 01–06',1518,299,34,SEA,'Medium','l',313,a)
    x=73;w=854;h=200
    mids=[311,538,765]
    for j,q in enumerate(mids[:2]):
        k=ss(t,1.08+.35*j,.83)
        if k>.002:junction(c,x+w-4,q,1103,538,k,[SEA,BAY,PLUM][j])
    # Returning players bypass first-time binding entirely.
    r=ss(t,1.85,.73)
    if r>.002:
        line(c,(922,807),(1084,807),alpha(PLUM,.85*r),6,r)
        dot(c,1084,807,7,alpha(PLUM,r))
    a=soft(t,2.27,.75)
    if a>.001:
        x0=1086+(1-a)*32
        mat.card(c,x0,762,760,96,23,white,a,1.10)
        tx(c,'已绑定',x0+35,823,39,PLUM,'Bold','l',151,a)
        tx(c,'更新后用原账号直接进服',x0+207,823,38,DEEP,'Medium','l',515,a)
    for j in range(2):
        u=ss(t,2.47+j*.25,.83)
        if u>.002:junction(c,1447,538,1565,430+210*j,u,SEA if not j else BAY)
    for j,data in enumerate((('电脑新手','01','02','学会操作，再装便携版',SEA),('安卓新手','06','','从下载安装到启动',BAY),('本服老玩家','10','','先让原实例自动更新',PLUM))):
        title,no,nxt,sub,col=data
        anim=soft(t,.5+j*.32,.82)
        if anim<.001:continue
        y=mids[j]-h/2+(1-anim)*33
        mat.card(c,x,y,w,h,26,white,anim,1.21)
        px=x+15;py=y+15
        if j:preview(c,images[j],px,py,302,170,17,anim)
        tx(c,title,x+351,y+85,49,DEEP,'Bold','l',213,anim)
        q=soft(t,.73+j*.32,.45)
        left=x+585
        box(c,left,y+35,93,63,17,alpha(mat.pair(col,white,.89),q))
        centered(c,no,left+46.5,y+65,41,col,'Bold',90,q)
        if nxt:
            line(c,(left+95,y+66),(left+135,y+66),alpha(col,q),4,q)
            dot(c,left+134,y+66,5,alpha(col,q))
            box(c,left+138,y+35,93,63,17,alpha(mat.pair(col,white,.89),q))
            centered(c,nxt,left+184.5,y+65,41,col,'Bold',90,q)
        tx(c,sub,x+351,y+154,37,OCEAN,'Medium','l',473,q)
    u=soft(t,1.86,.8)
    if u>.001:
        y=342+37*(1-u)
        mat.card(c,1086,y,370,392,29,white,u,1.25)
        preview(c,images[3],1100,y+14,342,192,17,u)
        centered(c,'07',1271,y+254,62,SEA,'Bold',327,u)
        centered(c,'本服绑定与登录',1271,y+332,45,DEEP,'Bold',330,u)
    for j,(key,txt,col) in enumerate([('08','游戏操作',SEA),('09','视频设置',BAY)]):
        a=soft(t,2.64+.27*j,.66)
        if a<.001:continue
        y=340+j*210+(1-a)*26
        mat.card(c,1550,y,296,180,28,white,a,1.)
        centered(c,key,1698,y+54,51,col,'Bold',235,a)
        centered(c,txt,1698,y+125,43,DEEP,'Bold',250,a)
    o.sub(c,1,t-.53,L-.99)
    c.restore()
    q=max(start,end)
    x,y,w,h=[mix(a,b,q) for a,b in zip((88,226,302,170),(0,0,W,H))]
    # The real camera approaches the desk while a single image stays on the card.
    if t<3.83:preview(c,images[0],x,y,w,h,17*(1-q))
    if t>2.63:
        c.save();c.clipRect(R(x,y,w*ss(t,2.63,1.2),h))
        preview(c,images[4],x,y,w,h,17*(1-q))
        c.restore()

class Zero(o.Overview):
    def __init__(self):
        super().__init__()
        b,s,c=surface()
        o.desk_part(c,2,0,(SECS[3]-SECS[2])/60,self.calls[:3])
        import cv2
        source=Rush('../../take-reel/rimport01.mp4')
        try:old=source(14)
        finally:source.close()
        bind=Path(os.environ['WEB'])/'assets'/'help'/'20261219'/'binding.png'
        pixels=cv2.imdecode(np.frombuffer(bind.read_bytes(),np.uint8),cv2.IMREAD_COLOR)
        sample=native(cv2.cvtColor(pixels,cv2.COLOR_BGR2BGRA))
        self.images=(self.calls[5](959),loadpic('stills/shot-06-28.png'),old,sample,native(b,True))
        o.ROUTE_MAP=lambda c,t,L,feeds:joinmap(c,t,L,feeds,self.images)
    def draw(self,b,c,fr):
        if fr<960:pic(c,self.calls[5](fr),0,0,W,H)
        else:super().draw(b,c,fr)
def test():
    prep();z=Zero();b,s,c=surface()
    dest=root().parent/'atlas-inspect';dest.mkdir(parents=True,exist_ok=True)
    shots=[]
    for t in (15.94,16.69,17.9,20.4,23.68,24.45,25.3,29,33,39,49,60):
        c.clear(white);z.draw(b,c,round(t*60));shots.append(cv2.resize(b[:,:,:3],(382,215),interpolation=cv2.INTER_AREA))
        if t==20.4:(dest/'open.jpg').write_bytes(cv2.imencode('.jpg',b[:,:,:3],[1,96])[1].tobytes())
    z.close()
    (dest/'opening.jpg').write_bytes(cv2.imencode('.jpg',np.vstack([np.hstack(shots[j:j+3]) for j in range(0,len(shots),3)]),[1,94])[1].tobytes())
def leader(f,place):
    v=place/'base.mp4'
    stage=place/'wip.mp4'
    z=Zero();b,s,c=surface();last=None
    o1=writer(stage,3,'16','veryfast')
    try:
        for i in range(SECS[-1]):
            c.clear(white)
            z.draw(b,c,i)
            if i in (SECS[3]-1,SECS[5]-1):last=native(b,True)
            for k,span in ((3,42),(5,36)):
                j=i-SECS[k]
                if 0<=j<span:expose(c,b,'sketch',None,last,j,span,k)
            o1.stdin.write(b.data)
            if i%600==0:print('00',i,flush=True)
    finally:
        z.close();o1.stdin.close();ok=o1.wait()
    assert ok==0 and duration(stage)==SECS[-1]
    stage.replace(v)
    return v
def export(force=False):
    import atlas_episode,hashlib
    from types import SimpleNamespace
    f=prep()
    final=out()/'分集'/f.file.name
    sub=out()/'分集字幕'/f.sub.name
    src=Path(os.environ['PREV'])/'分集'/f.file.name
    folder=root()/'00'/'assembly';folder.mkdir(parents=True,exist_ok=True)
    if final.exists() and not force:raise FileExistsError(final)
    clean=folder/'base.mp4'
    if force or not clean.is_file():clean=leader(f,folder)
    chapters,subs,idx=o.listing()
    meta(folder/'chapters.txt',chapters,SECS[-1]);dump(folder/'text.srt',subs)
    sheet=tc.read_sheet(Path(os.environ['MAP'])/'credits.local.json')
    with TemporaryDirectory(dir=folder) as d:
        tmp=Path(d)/'mix.mp4';q=Path(d)/'00.mp4'
        run('-i',clean,'-i',src,'-f','ffmetadata','-i',folder/'chapters.txt','-map','0:v:0','-map','1:a:0','-map_chapters','2','-c','copy','-movflags','+faststart',tmp)
        tc.credit(tmp,q,sheet,'00',high_quality=True)
        atlas_episode.verify(q,SimpleNamespace(total=SECS[-1],labels=chapters))
        assert tc.audio_hash(q)==tc.audio_hash(src)
        proof=dict(episode='00',frames=SECS[-1],base=SECS[-1],chapters=len(chapters),subtitles=len(subs),length=SECS[-1]/60,credit=sheet['00'],filename=final.name,sha256=hashlib.sha256(q.read_bytes()).hexdigest())
        (folder/'verified.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf8')
        (folder/'edit.json').write_text(json.dumps(dict(episode=f.key,frames=SECS[-1],chapters=chapters),ensure_ascii=False,indent=2),encoding='utf8')
        for file in final,sub:file.parent.mkdir(exist_ok=True,parents=True)
        q.replace(final);shutil.copyfile(folder/'text.srt',sub)
        print('VERIFIED',final.name,proof['sha256'][:12])
if __name__=='__main__':
    if 'render' in sys.argv:export('force' in sys.argv)
    else:test()
