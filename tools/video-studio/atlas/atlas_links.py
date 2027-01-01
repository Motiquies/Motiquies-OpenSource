"""Paper route in and out of the existing lesson cards. Never reconstruct an app window."""
from atlas_edit import *
from route_motion import Route
from follow_real import cut
from shore import Rush
from trail_plan import FILMS
from pen import pic
from functools import lru_cache
from titles import endlinks
from render import expose
from contextlib import contextmanager

# A thumbnail is a crop of a real lesson. The expanding paper uses the matching
# shot's complete frame. x,y,w,h are coordinates on the 1920x1080 master.
RAIL=(62,147,1135,715)
RETAKE=(68,154,1364,680)
WIDE=(61,144,1797,724)
SHEET=(0,0,1920,1080)
# The poster may be a later view from the same step. This does not move the chapter start.
import pc_guide_picks as pcp
THUMB_SOURCE=pcp.THUMB_SOURCE.copy()
PICKS={**pcp.PICKS,
'06':{0:(1,4.5),2:(0,1.3),4:(1,3.8),8:(1,3.1),14:(1,5.4),16:(0,3.5),26:(1,4.3)},
'07':{0:(0,.25),4:(0,1.3),7:(0,3.5),9:(1,3.8),10:(1,1.3),11:(3,6.7),12:(1,5.2),13:(3,5.8),16:(0,3.7),18:(1,3.8),20:(0,5.5),21:(1,4.4)},
'08':{2:(0,3.5),3:(0,5.),9:(0,3.2),5:(1,5.1),8:(0,5.8),10:(2,4.5),12:(1,5.8),14:(1,5.2)},
'09':{0:(0,4.1),1:(1,5.65),6:(0,6.1),13:(1,1.45),20:(0,4.3),3:(1,4.5),10:(0,4.8),14:(0,4.6),17:(1,4.2)},
'12B':{0:(1,4.),2:(0,4.3),4:(0,4.4),5:(1,4.9),7:(0,4.3)},
'10':{0:(2,4.6),1:(0,5.5),5:(1,4.8),6:(1,6.3)},
'10A':{0:(2,5),1:(2,1.55),2:(0,5.8),3:(0,4.8)},
'10B':{0:(3,4.7),1:(0,7.7),2:(1,5.5),3:(3,4.6),4:(0,7.7)},
'10C':{0:(1,6.5),1:(1,9.4),2:(0,4.4),3:(1,7.2),4:(0,6.0)},
'01A':{
    0:(0,4.3),1:(1,4.4),3:(1,5.8),5:(4,3),6:(6,1.8),7:(5,2.4),
    8:(6,1.1),9:(13,3.08),10:(0,5.),11:(2,3.),12:(2,8.0)}}
THUMB_SOURCE.update({'12A':{8:9}})
PICKS.update({
'11':{0:(0,4.7),1:(0,5.4),4:(1,6.8),5:(1,5.7)},
'11A':{0:(0,3.8),5:(0,5.4),6:(0,4.1)},
'11B':{0:(1,5.8),1:(1,6.7),2:(0,3.7)},
'12':{0:(1,5.92),1:(0,4.13),2:(1,1.94),6:(1,3.6),8:(1,2.7)},
'12A':{0:(1,3.52),1:(0,3.92),2:(1,4.41),3:(1,4.94),5:(0,5.23),8:(0,4.88),10:(1,4.1),14:(1,3.8),15:(0,3.6)},
'12C':{0:(0,3.74),2:(0,6.75),3:(1,4.48),4:(0,5.83),5:(1,5.41)},
'13':{0:(0,3.9),2:(0,4.7),5:(0,5.0),7:(0,3.7),8:(0,3.2),12:(0,4.5),13:(0,5.9)},
'13A':{0:(1,6.9),1:(1,4.1),3:(1,7.4),5:(0,8.1),6:(1,3.7),8:(0,6.9)}
})
def view(f,n,atend=False):
    if n in {'11':(0,1,4,5),'11A':(0,5,6),'11B':(0,1,2)}.get(f.key,()):return WIDE
    if f.key=='01A' and n==12:return WIDE
    if (f.key,n) in {('12',0),('12C',2),('06',3),('07',8),('08',7),('12B',5)}:return WIDE
    if f.key in ('13','13A') or (f.key=='12' and n not in {3,4}) or (f.key=='12A' and n in {0,1,3,4,5,6,8,9,11,12,14}) or (f.key=='12C' and n!=3):return (63,146,1280,720)
    i=shot(f,n);k=f.path[n]
    if k==(4,22) or (f.key=='07' and n in (8,9,17,19)):return WIDE
    if f.key=='01' and n in (0,11,20):return WIDE
    if f.key=='09' and n in (1,13):return WIDE
    if f.key=='10' and n in (1,2,3,4):return WIDE
    if f.key=='08' and n==9:return (52,176,1135,710)
    if f.key in {'10A','10B','10C'} or (f.key=='10' and n in {0,1,5,6}):return (63,146,1280,720)
    if getattr(i,'retake',''):return RETAKE
    if getattr(i,'motion','') or getattr(i,'interlude',''):return WIDE
    if f.key=='01A' and n in {3,10} and atend:return WIDE
    if k in labfilm.notes or k in sequences.ANNOTATIONS:return RAIL
    return SHEET
def small(section,r):
    return cut(section,*r,612)
def at(f,n,local):
    """If a shot is in the render queue, evaluate it without disturbing that job."""
    path=cutfile(f,n)
    if path.is_file():
        t=Rush(path)
        try:
            assert t.n==shot(f,n).frames and t.fps==60
            return t(local)
        finally:t.close()
    i=shot(f,n);b,s,c=surface()
    act=story.Trail(i,ITEMS,G)
    try:
        doframe(act,b,c,local)
        return native(b,True)
    finally:act.close()
def sidenote(key):
    t=FILMS[key]
    if key=='01A':
        # Never borrow the pointer from the superseded tool list.
        s=Path(os.environ['RET'])/'pc-review'/'tools-motion.mp4'
        clip=Rush(cutfile(t,0)) if cutfile(t,0).is_file() else Rush(s)
        try:
            frame=clip(round(clip.fps*4.3))
            return small(frame,tuple(round(v*frame.width()/1920) for v in WIDE))
        finally:clip.close()
    n={'01A':0,'13':1,'10B':1,'10A':1,'12B':1,'11':1,'11A':0,'11B':0,'07':1}.get(key,0)
    v=Rush(Path(os.environ['PREV'])/'分集'/t.file.name)
    try:return small(v(t.intimes[t.path[n]]+148),WIDE)
    finally:v.close()
class Span:
    def __init__(self,p):
        self.p=p;f=p.f
        frames={}
        for k in p.book.steps():
            if k.pos<0:
                frames[k.id]=sidenote(k.link);continue
            pos=k.pos;n=THUMB_SOURCE.get(f.key,{}).get(pos,pos);i=shot(f,n)
            local=int(k.sample*i.frames)
            selected=PICKS.get(f.key,{}).get(pos)
            if selected:
                l,u=selected
                assert l<len(i.sub),(pos,l)
                local=i.local[l]+min(round(u*60),i.local[l+1]-i.local[l]-1)
            rep=at(f,n,local)
            frames[k.id]=small(rep,pcp.THUMB_BOX.get(f.key,{}).get(pos,view(f,n)))
        self.r=Route(f.key,p.book.lead,p.stops,p.book.links(),frames,tag=' ',advice=p.book.foot)
        self.active=None
    def setup(self,ev):
        self.close()
        self.active=ev
        f=self.p.f
        self.r.panels={k.id:view(f,k.pos) for k in self.p.pivots}
        if ev.kind=='map':
            self.b=at(f,0,0)
        if ev.kind=='move':
            n=ev.pos
            self.a=at(f,n-1,shot(f,n-1).frames-1)
            self.b=at(f,n,0)
            self.r.panels[str(ev.source)]=view(f,n-1,True)
        if ev.kind=='end':
            self.v=Rush("footage/"+f.scene+".mp4")
            self.a=at(f,ev.pos,shot(f,ev.pos).frames-1)
            self.flat=self.a.toarray()
    def draw(self,ev,j,b,c):
        if self.active!=ev:self.setup(ev)
        if ev.kind=='map':
            self.r.paint(c,j/60,ev.length/60,into=self.b)
        elif ev.kind=='move':
            self.r.jump(c,str(ev.source),str(ev.pos),j/60,ev.length/60,self.a,self.b)
        elif ev.kind=='end':
            endlinks(c,self.p.f,j,self.v)
            if j<35:expose(c,b,'sketch',self.flat,self.a,j,35,self.p.f.no)
        else:raise ValueError(ev)
    def close(self):
        if hasattr(self,'v'):
            self.v.close();del self.v
        self.active=None
def movie(folder,ev):
    return folder/(str(ev.begin).zfill(6)+'-'+ev.kind+'.mp4')
def links(p,folder,force=False):
    folder.mkdir(exist_ok=True,parents=True)
    scene=None
    for ev in p.events:
        if ev.kind=='film':continue
        dest=movie(folder,ev)
        if ev.kind=='origins':
            from repair_window import render
            render(dest)
            assert duration(dest)==ev.length
            continue
        refresh=ev.kind in force if isinstance(force,(set,tuple,list)) else force
        if dest.exists() and not refresh:
            assert duration(dest)==ev.length
            continue
        if scene is None:scene=Span(p)
        before=time.monotonic()
        b,s,c=surface();stage=dest.with_suffix('.joining.mp4')
        wr=writer(stage,3,'16','veryfast')
        try:
            for j in range(ev.length):
                scene.draw(ev,j,b,c)
                wr.stdin.write(b.data)
        finally:
            scene.close()
            wr.stdin.close();rc=wr.wait()
        assert rc==0 and duration(stage)==ev.length
        stage.replace(dest)
        print(p.f.key,ev.pos,ev.kind,ev.length,round(time.monotonic()-before,2),flush=True)
    if scene is not None:scene.close()
def proof(p,frames,folder,size=510,cols=2):
    import numpy as np
    folder.mkdir(parents=True,exist_ok=True)
    t=Span(p)
    b,s,c=surface()
    arr=[]
    try:
        for which,pos,tick in frames:
            e=next(a for a in p.events if a.kind==which and a.pos==pos)
            j=round(tick*e.length) if isinstance(tick,float) else tick
            t.draw(e,max(0,min(e.length-1,j)),b,c)
            arr.append(cv2.resize(b[:,:,:3],(size,round(size*9/16)),interpolation=cv2.INTER_AREA))
    finally:t.close()
    while len(arr)%cols:arr.append(arr[0]*0)
    m=np.vstack([np.hstack(arr[k:k+cols]) for k in range(0,len(arr),cols)])
    (folder/('route-'+p.f.key+'.jpg')).write_bytes(cv2.imencode('.jpg',m,[1,95])[1].tobytes())
if __name__=='__main__':
    for key in sys.argv[1:]:
        p=Plan(start(key))
        step=next(a for a in p.events if a.kind=='move')
        proof(p,[('map',0,x) for x in (.16,.41,.71,.91,.966,.999)]+[('move',step.pos,x) for x in (.2,.5,.89,.999)]+[('end',len(p.f.path)-1,x) for x in (.04,.6)],root().parent/'atlas-inspect',416,3)
