"""Source-clock editing for the offline, fully observed Windows lessons.
No OS interaction. The cursor, titles, sources and masks occupy separate layers.
"""
import quiet,cv2,os,sys,math,json,hashlib,shutil,subprocess,bisect,time,dataclasses
from pathlib import Path
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from pen import *
from shore import Rush,native
import folio as mat
import route_motion as route
from coast_blocks import grass,beacon,block,spruce
from atlas_stage import out as bookdir,root,writer,run,duration
from types import SimpleNamespace
from review_motion import JADE,PLUM,OCEAN,WARM,DEEP,TEXT,SNOW,MINT,write,blend
from route_motion import rc,ss,cover,SEA,BAY,ALERT
from tempfile import TemporaryDirectory
from field_dialogue import refine, captions as visible_notes

WORK=Path(os.environ['RET'])
SOURCE=WORK/'takes'
HOT=(58,137,1804,734)
def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def cropa(r):return [r[0],r[1],r[2]-r[0],r[3]-r[1]]
def clip(x,l,r):return min(max(l,x),r)
def area(center,w,r=HOT):
    x,y=center
    h=w*r[3]/r[2]
    return (x-w/2,y-h/2,w,h)
def fitted(rect,view,drive=1.,bounds=(0,0,1920,1080)):
    x,y,w,h=rect
    X,Y,W,H=bounds
    r=view[2]/view[3]
    size=min(W,r*H,max(w*drive,(h+80)*r,(460 if w<240 else 790)))
    return (clip(x+w/2-size/2,X,X+W-size),clip(y+h/2-size/r/2,Y,Y+H-size/r),size,size/r)
def frame_stream(file):
    cap=cv2.VideoCapture(str(file),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    if not cap.isOpened():raise FileNotFoundError(file)
    return cap
class Original:
    def __init__(self,p):
        self.v=frame_stream(p);self.i=-1;self.memo=None
    def __call__(self,i):
        i=int(i)
        if self.i!=i:
            if self.i>i or self.i+70<i:
                self.v.set(1,i);self.i=i-1
            while self.i<i-1:
                self.v.grab();self.i+=1
            ok,b=self.v.read()
            if not ok:raise EOFError(i)
            self.i=i
            self.buf=cv2.cvtColor(b,cv2.COLOR_BGR2BGRA)
            self.memo=native(self.buf,False)
        return self.memo
    def close(self):self.v.release()
@lru_cache(maxsize=4)
def source(file):return Original(file)

@dataclass
class Cue:
    id:str
    chapter:str
    text:str
    side:str
    n:int
    file:str=''
    src0:int=0
    src1:int=0
    rate:int=30
    focus:tuple=()
    tap:tuple=()
    rect:tuple=()
    bounds:tuple=()
    avoid:tuple=()
    cam:tuple=()
    tone:int=JADE
    rail:int=0
    state:str=''
    title:str=''
    scene:str='take'
    contiguous:bool=False
    first:int=0
    def sample(self,j):
        q=j/self.n
        return min(self.src1-1,self.src0+(self.src1-self.src0)*q) if self.src1 else 0
    def speed(self):return (self.src1-self.src0)*60/(self.rate*self.n)
    def hold(self):return self.n/60.
def active_area(e,box=None):
    cx,cy,w=e.cam
    vx,vy,vw,vh=box or HOT
    r=vw/vh
    x,y,L,H=e.bounds
    w=min(w,L,H*r)
    return (clip(cx-w/2,x,x+L-w),clip(cy-w/(2*r),y,y+H-w/r),w,w/r)

@lru_cache(64)
def mark_shape(l,t,w,h,r):return sk.RRect.MakeRectXY(R(l,t,w,h),r,r)
def outline(c,desk,src,where,k,tint=JADE):
    if not where or k<.01:return
    X,Y,W,H=desk
    sx=W/src[2]; sy=H/src[3]
    x,y,w,h=where
    m=9+4*(1-k)
    a=max(X+8,X+(x-src[0])*sx-m)
    b=max(Y+8,Y+(y-src[1])*sy-m)
    g=min(X+W-8,X+(x+w-src[0])*sx+m)
    j=min(Y+H-8,Y+(y+h-src[1])*sy+m)
    if g-a<20 or j-b<16:return
    radius=min(17,(g-a)*.21,(j-b)*.24)
    rr=sk.RRect.MakeRectXY(R(a,b,g-a,j-b),radius,radius)
    c.save();c.clipRRect(rr,sk.ClipOp.kDifference,True)
    c.drawRect(R(*desk),paint(alpha(0xff0a2833,.122*k)));c.restore()
    for tint0,lw in ((0x5c072733,15),(white,12),(tint,6.8)):
        c.drawRRect(rr,sk.Paint(Color=alpha(tint0,k),AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=lw))

def data_frame(e,t,c,desk,camera,withmark=True):
    ui=source(e.file)
    fr=math.floor(t+.00001)
    src=ui(fr)
    corrected=Path(e.file).name=='repair-04-provider.mp4'
    X,Y,W,H=desk; ax,ay,w,h=camera
    c.save();rc(c,*desk,19)
    pic(c,src,*desk,1,camera)
    if corrected:
        from repair_canvas import adjust
        c.save();c.translate(X,Y);c.scale(W/w,H/h);c.translate(-ax,-ay)
        adjust(c,'repair-04-provider',fr,'clean')
        c.restore()
    # Crop, then mask only the user's name/portrait if an opened menu reaches it.
    for time_range,frame_rect in e.avoid:
        if time_range[0]-.06<=t/e.rate<=time_range[1]+.07:
            ax0,ay0,w0,h0=frame_rect
            if ax0>=ax+w or ay0>=ay+h or ax0+w0<=ax or ay0+h0<=ay:continue
            l=X+(ax0-ax)*W/w
            b=Y+(ay0-ay)*H/h
            box(c,l-1,b-1,w0*W/w+2,h0*H/h+2,1,0xff203442)
    if withmark and e.focus:
        a,b=e.focus; age=t/e.rate
        span=(b-a)
        k=min(gate(age,a,a+min(.10,span*.21)),gate(b-age,0,min(.075,span*.19)))
        outline(c,desk,camera,e.rect,k,JADE if e.tap else e.tone if e.tone!=JADE else 0xffae5517)
    if corrected:
        c.save();c.translate(X,Y);c.scale(W/w,H/h);c.translate(-ax,-ay)
        adjust(c,'repair-04-provider',fr,'pointer',t)
        c.restore()
    c.restore()

def photo(file,frame,xywh):
    img=source(str(file))(frame)
    x,y,w,h=map(int,xywh)
    return img.makeSubset(sk.IRect.MakeXYWH(x,y,w,h))

def caption(c,lines,j,n,tint=JADE):
    texts=lines.split('|')
    assert len(texts)<=2
    q=1-ss(j,0,14)
    if not texts[-1]:return
    width=max(measure(t,44,'Medium') for t in texts)
    h=146 if len(texts)>1 else 111
    width=min(1810,max(width+156,822))
    left=(1920-width)/2;top=965-h/2
    c.save();c.translate(left,top+4*q)
    mat.card(c,0,0,width,h,22,white,1,1.18)
    box(c,24,21,8,h-42,4,tint)
    for i,line0 in enumerate(texts):
        centered(c,line0,12+width*.5,h*.5+(i-(len(texts)-1)*.5)*54+6*q*(i+1),44,DEEP,'Medium',width-105,1)
    c.restore()

def heading(c,key,e,previous,j,total,step):
    # The right-hand count shows where we are in the process, never an invented UI.
    x=54;y=22
    mat.card(c,x,y,1812,92,23,white,1,.91)
    a=ss(j,0,22)
    v=e.tone
    write(c,key,92,84,42,v,'Bold',121)
    line(c,(219,46),(219,91),0xffcadddf,2.1)
    write(c,e.chapter,249,83+5*(1-a if not previous or previous.chapter!=e.chapter else 0),39,DEEP,'Bold',730)
    w=804 if not e.title else 617
    if e.title:
        write(c,e.title,938,81,30,TEXT,'Medium',275,1,'r')
    if e.state:
        state=e.state
        c.save()
        box(c,1004,38,604,60,16,mat.pair(v,white,.914))
        write(c,state,1306,79+(1-a)*6*(previous is None or previous.state!=e.state),30,v,'Bold',565,1,'c')
        c.restore()
    label=e.side
    write(c,label,1827,80,29,v,'Medium',201,1,'r')
    # Progress stays well below the text. Clock advances through long waits.
    line(c,(72,113),(1845,113),0x3865b1ae,2)
    line(c,(72,113),(1845,113),v,3.5,step/total)

def stage(c,e,key,j,prev,next0,total,overall):
    surface0=mat.substrate(1)
    pic(c,surface0,0,0,1920,1080)
    heading(c,key,e,prev,j,total,overall)
    desk=HOT
    bg=active_area(e,desk)
    def join(a,b,q):return tuple(mix(i,k,q) for i,k in zip(a,b))
    # Hold during a mouse-down and place the movement after the native button response.
    if prev and e.contiguous:
        d=min(51,e.n*.32)
        if e.focus:
            until=(e.focus[0]*e.rate-e.src0)/max(.00001,e.src1-e.src0)*e.n
            d=min(d,max(23,until+14))
        if j<d:bg=join(active_area(prev,desk),bg,ss(j,0,d))
    mat.card(c,desk[0]-5,desk[1]-5,desk[2]+10,desk[3]+10,23,white,1,.91)
    data_frame(e,e.sample(j),c,desk,bg,True)
    if getattr(e,"guide",None):e.guide(c,j,e.n,desk,bg)
    age=getattr(e,'offset',0)+j
    if e.text and age<getattr(e,'speak',e.n):
        caption(c,e.text,age,getattr(e,'speak',e.n),e.tone)

def add_evidence(collection,doc,tables,article,*,override=None):
    q=read(doc)
    file=SOURCE/q['source']
    rate=q['fps'];rect=cropa(q['guest_rect'])
    avoid=[(s['time_s'],cropa(s['rect'])) for s in q.get('avoid_identity',[]) if s['rect'][0]>=rect[0] and s['rect'][1]>=rect[1] and s['rect'][2]<=rect[0]+rect[2] and s['rect'][3]<=rect[1]+rect[3]]
    if os.environ.get('MQ_PLAN_ONLY')!='1':
        if not file.is_file():raise FileNotFoundError(file.name)
    for e in q['events']:
        i=e['id']
        if i not in tables:continue
        chapter,st,tint=article[i[0]] if i not in article else article[i]
        text,cam=tables[i]
        k=override.get(i,e['rate']) if override else e['rate']
        t=e['in_frame'];end=e['out_frame_exclusive']
        char=len(text.replace('|',''))
        sec=max(2.25,min(char/7.7+.24,6.45),(end-t)/rate/k)
        n=round(sec*60)
        tap=e['click_window_s']
        label='教学机实拍'
        speed=(end-t)/rate/sec
        if speed>1.1:label=f'等待 ×{speed:.1f}'.rstrip('0').rstrip('.')
        elif speed<.96:label=f'慢放 ×{speed:.2f}'
        close=bool(collection and collection[-1].file==str(file) and collection[-1].src1==t)
        collection.append(Cue(i,chapter,text,label,n,str(file),t,end,rate,tuple(e['focus_s'] or ()),tuple(tap or ()),tuple(e['rect_xywh'] or ()),rect,avoid,cam,tint,state=st,contiguous=close))

def site(collection,name,script,chapter,tint=OCEAN):
    marks=read(WORK/'acquire'/'tracks'/(name+'.json'))
    path=WORK/'acquire'/marks['file']
    if os.environ.get('MQ_PLAN_ONLY')!='1':
        if hashlib.sha256(path.read_bytes()).hexdigest()!=marks['sha256']:raise ValueError(path.name)
    for idx,row in enumerate(script):
        time0,time1,cam,ev,txt=row
        a=round(time0*60);b=min(marks['frames'],round(time1*60) if time1 else marks['frames'])
        vals=marks['events'][ev] if ev is not None else {}
        label=vals.get('url',marks['entry']).split('://')[-1].rstrip('/')
        rect=vals.get('rect')
        tap=next(((v['t'],v['t']) for v in marks['events'] if v['kind'].startswith('click') and a<=v['t']*60<b),())
        n=round(60*max((b-a)/60,len(txt.replace('|',''))/7.55+.45,3.15))
        focus=(max(a/60+.30,vals.get('t',0)-1.29),b/60-.055) if rect else ()
        collection.append(Cue(name+str(idx),chapter,txt,'官网实录',n,str(path),a,b,60,focus,tap,rect,(0,0,1920,1080),(),cam,tint,state=label,contiguous=idx!=0))

def note_txt(e):
    return e.text.replace('|','\n')
def mmss(n):
    t=round(n*1000/60)
    return f'{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02},{t%1000:03}'
class Sequence:
    def __init__(self,key,title,file,events,panels,connections,advice,tail,enter=12.0):
        refine(key,events)
        self.title=title;self.file=file;self.key=key;self.items=events;self.idx={e.id:j for j,e in enumerate(events)}
        assert len(self.idx)==len(self.items)
        self.enter=round(enter*60);self.end=606;self.panels=panels;self.advice=advice;self.links=connections;self.tail=tail
        self.labels=[(0,'本集路线')];last='';pos=self.enter;self.t0=[];self.m=None
        for i,e in enumerate(events):
            self.t0.append(pos);e.first=pos
            if last!=e.chapter:
                self.labels.append((pos,e.chapter))
                last=e.chapter
            pos+=e.n
        self.finish=pos;self.total=pos+self.end
        self.labels.append((pos,'接下来'))
        self.folder=root()/key/'assembly';self.folder.mkdir(parents=True,exist_ok=True)
    def draw(self,b,c,fr):
        if fr<self.enter:
            if not self.m:self.route()
            self.m.paint(c,fr/60,self.enter/60,into=self.entrance)
        elif fr>=self.finish:
            self.close(b,c,fr-self.finish)
        else:
            n=bisect.bisect_right(self.t0,fr)-1
            e=self.items[n]
            if e.scene=='take':
                stage(c,e,self.key,fr-e.first,self.items[n-1] if n else None,self.items[n+1] if n+1<len(self.items) else None,self.total,fr)
            else:self.explain(c,e,fr-e.first)
    def still(self,ident,q=.55):
        b,s,c=surface()
        e=self.items[self.idx[ident]]
        self.draw(b,c,e.first+round(q*(e.n-1)))
        return s.makeImageSnapshot()
    def route(self):
        images={}
        segments=[]
        for key,col,lane,title,short,branch,ref in self.panels:
            item=self.items[self.idx[ref]]
            label=mmss(item.first)[3:8]
            segments.append(route.Stop(key,col,lane,title,short,label,branch))
            if item.file:
                fr=min(item.src1-1,round(sum(item.focus)*item.rate/2)) if item.focus else math.floor(item.sample(.48*item.n))
                plane=active_area(item,(0,0,16,9))
                v,s,c=surface(640,360)
                data_frame(item,fr,c,(0,0,640,360),plane,False)
                images[key]=s.makeImageSnapshot()
            else:images[key]=self.still(ref)
        self.m=route.Route(self.key,self.title,segments,self.links,images,' ',self.advice)
        ix=self.items[0]
        self.entrance=self.still(ix.id,0);self.m.panels={segments[0].key:HOT if ix.file else (0,0,1920,1080)}
    def close(self,b,c,frame):
        import returning as rt
        t=frame/60
        if not hasattr(self,'last'):self.last=self.still(self.items[-1].id,1)
        if frame<110:pic(c,self.last,0,0,W,H)
        lum=rt.glass(self.last,gate(t,.33,1.1)*(1-gate(t,4.46,5.03)))
        def landing(paper):
            rt.pigment(c,lum,2 if paper else 1)
            if paper:
                mark(c,474,195,972,t-4.92,1,1.53)
                tx(c,'motiquies.yuchan.moe',960,560,56,DEEP,'Bold','c',1160,gate(t,5.68,6.33))
            else:
                q=gate(t,1.02,1.61)
                tx(c,'Motiquies    /    第 '+self.key+' 集',960,190,36,0xffa6e9e5,'Medium','c',1100,q)
                centered(c,self.tail[0],960,379,135,white,'Bold',1600,q)
                centered(c,self.tail[1],960,562,50,white,'Medium',1695,gate(t,1.36,1.84))
            for i,(num,short,label) in enumerate(self.tail[2:]):
                w=720;x=226+i*(w+28);a=gate(t,1.43+i*.13,1.95+i*.13);y=711+(1-a)*43
                mat.card(c,x,y,w,195,31,white,a,1.2)
                col=JADE if i==0 else BAY
                box(c,x+26,y+35,157,126,23,alpha(mat.pair(col,white,.9),a))
                centered(c,num,x+104,y+96,53,col,'Bold',125,a)
                tx(c,short,x+212,y+78,32,TEXT,'Medium','l',475,a)
                tx(c,label,x+212,y+142,44,DEEP,'Bold','l',475,a)
        if t<1.62:rt.front(c,lambda:rt.pigment(c,lum,0),ss(t,.61,.58))
        if t<5.28:
            rt.front(c,lambda:landing(False),ss(t,.88,.63));rt.motes(c,11,t-.86,False)
        if t>=4.58:
            rt.front(c,lambda:landing(True),ss(t,4.58,.63));rt.motes(c,34,t-4.61,True)
    def notes(self):
        srt=[];count=1
        captions=[(0,self.enter,self.advice)]+list(visible_notes(self.items))
        captions.extend([(self.finish+88,self.finish+276,self.tail[1]),(self.finish+308,self.total-10,'　'.join(a+' · '+c for a,b,c in self.tail[2:]))])
        for a,b,t in captions:
            srt.append(f'{count}\n{mmss(a)} --> {mmss(b)}\n{t}\n');count+=1
        (self.folder/'text.srt').write_text('\n'.join(srt),encoding='utf-8-sig')
        metadata=[';FFMETADATA1']
        for i,(a,t) in enumerate(self.labels):
            b=self.labels[i+1][0] if i+1<len(self.labels) else self.total
            metadata.append(f'[CHAPTER]\nTIMEBASE=1/60\nSTART={a}\nEND={b}\ntitle={t}')
        (self.folder/'chapters.txt').write_text('\n'.join(metadata)+'\n',encoding='utf8')
        public=[{'n':e.id,'start':e.first,'frames':e.n,'text':note_txt(e) if not e.offset else '', 'caption_frames':e.speak if not e.offset else 0,'scene':e.scene,'group':e.chapter,'take':Path(e.file).name,'source_first':e.src0,'source_end_exclusive':e.src1,'speed':round(e.speed(),3)} for e in self.items]
        (self.folder/'steps.json').write_text(json.dumps(public,ensure_ascii=False,indent=2),encoding='utf8')
    def sound(self,sfpath):
        # Standalone new chapters use the approved two recorded Foley files.
        # No background music is repeated. Never fall back to a new composition.
        import musiccut as mc,soundfile as sf
        mc.home=Path(os.environ['MAP']);mc.foley.cache_clear()
        plan=read(mc.home/'trails.local.json')
        for key in ('paper','keys'):
            info=plan['inputs'][plan['effects'][key]]
            assert hashlib.sha256((mc.home/(key+'.wav')).read_bytes()).hexdigest()==info['sha256']
        audio=np.zeros((self.total*800,2),np.float32)
        for i,(a,label) in enumerate(self.labels[:-1]):mc.effects(audio,a/60+.03,'swish' if i%2 else 'page',.054)
        for e in self.items:
            if e.tap and e.scene=='take' and e.src1>e.src0:
                point=((e.tap[0]+e.tap[1])*.5*e.rate-e.src0)/(e.src1-e.src0)
                if 0<=point<=1:mc.effects(audio,(e.first+point*e.n)/60-.055,'tap',.073)
            elif e.scene!='take':mc.effects(audio,e.first/60+.4,'page',.039)
        mc.coda(audio,self.finish/60)
        peak=float(abs(audio).max())
        assert .001<peak<10
        audio*=min(2.4,.62/peak)
        sf.write(str(sfpath),audio,48000,'PCM_24')
    def preview(self,ids,filename,cols=3,width=532):
        clips=[]
        for ident in ids:
            if type(ident)==tuple:label,q=ident
            else:label,q=ident,.60
            if label in ('map','end'):
                b,s,c=surface(); f=int(self.enter*q) if label=='map' else self.finish+int(self.end*q)
                self.draw(b,c,f);img=s.makeImageSnapshot()
            else:img=self.still(label,q)
            sm=cv2.resize(img.toarray()[:,:,:3],(width,round(width*9/16)),interpolation=cv2.INTER_AREA)
            cv2.rectangle(sm,(0,0),(40,17),(20,60,69),-1)
            cv2.putText(sm,label,(3,13),0,.4,(213,245,255),1,16)
            clips.append(sm)
        while len(clips)%cols:clips.append(sm*0)
        filename=Path(filename)
        filename.parent.mkdir(exist_ok=True,parents=True)
        filename.write_bytes(cv2.imencode('.jpg',np.vstack([np.hstack(clips[n:n+cols]) for n in range(0,len(clips),cols)]),[1,95])[1].tobytes())
    def audit(self):
        print(self.key,round(self.total/60,2),'seconds',len(self.items),'shots')
        for e in self.items:
            if e.file:
                assert e.src0<e.src1 and e.rate in (30,60) and e.src0>=0
                assert e.n>1
                if e.rect:
                    x,y,w,h=e.rect
                    a,b,l,m=active_area(e)
                    if x<a-2 or x+w>a+l+2 or y<b-2 or y+h>b+m+2:
                        print('framing',e.id,tuple(round(z) for z in (a,b,l,m)),e.rect)
            for line0 in e.text.split('|'):
                if measure(line0,44,'Medium')>1680:print('caption',e.id,line0)
            if not e.offset and len(e.text.replace('|',''))>e.speak/60*8.8:print('speed',e.id)
    def render(self,part=None):
        from atlas_episode import verify
        self.notes()
        groups=[('map',0)]
        groups.extend([(e.id,e.first) for e in self.items if e.first in {a for a,t in self.labels}])
        groups.extend([('end',self.finish),('sentinel',self.total)])
        dest=self.folder
        b,s,c=surface()
        outparts=[]
        for (key,start),(nexttag,stop) in zip(groups,groups[1:]):
            path=dest/('field-'+key+'.mp4')
            outparts.append((path,stop-start))
            if part is not None and key not in part:continue
            if part is None and path.is_file() and duration(path)==stop-start:continue
            t0=time.monotonic()
            tmp=path.with_suffix('.scratch.mp4')
            stream=writer(tmp,3,16,'veryfast')
            print(self.key,key,start,stop,flush=True)
            try:
                for i in range(start,stop):
                    self.draw(b,c,i);stream.stdin.write(b.data)
                    if i>start and not (i-start)%1200:print(self.key,key,i-start,'/',stop-start,round((i-start)/(time.monotonic()-t0),1),flush=True)
            finally:
                stream.stdin.close();rc=stream.wait()
            assert rc==0 and duration(tmp)==stop-start,tmp
            tmp.replace(path)
        if part is not None and not ({'assemble','index'} & set(part)):return
        names=['ffconcat version 1.0']
        for f,n in outparts:
            assert duration(f)==n
            names+=["file '"+f.name+"'",f'duration {n/60:.12f}']
        listing=dest/'field.ffconcat'
        listing.write_text('\n'.join(names)+'\n',encoding='ascii',newline='\n')
        if part is not None and 'index' in part:return
        with TemporaryDirectory(prefix='take-',dir=dest) as t:
            temp=Path(t);wav=temp/'mix.wav';movie=temp/'full.mp4'
            self.sound(wav)
            run('-f','concat','-safe','1','-auto_convert','0','-i',listing,'-i',wav,'-f','ffmetadata','-i',dest/'chapters.txt',
                '-map','0:v:0','-map','1:a:0','-map_chapters','2','-map_metadata','2','-video_track_timescale','15360','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',movie)
            verify(movie,self,True)
            f=bookdir()/'分集'/(self.key+'-'+self.file+'.mp4')
            f.parent.mkdir(exist_ok=True,parents=True)
            sub=bookdir()/'分集字幕'/(f.stem+'.srt');sub.parent.mkdir(exist_ok=True,parents=True)
            with movie.open('rb') as h:dig=hashlib.file_digest(h,'sha256').hexdigest()
            status=dict(episode=self.key,filename=f.name,length=self.total/60,frames=self.total,base=self.total,subtitles=sum(1 for _ in visible_notes(self.items))+3,credit=[],chapters=len(self.labels),sha256=dig)
            (dest/'verified.json').write_text(json.dumps(status,indent=2,ensure_ascii=False),encoding='utf8')
            movie.replace(f);shutil.copyfile(dest/'text.srt',sub)
            print('VERIFIED',self.key,self.total,dig[:16],flush=True)
