"""A non-destructive cut list. Hold on the route between independent tasks, never skip a frame.
The first and last frames of each shot are shared by its transition.
"""
from atlas_stage import *
from atlas_book import BOOK
import cinema,sequences,labfilm
from dataclasses import dataclass
from bisect import bisect_right
from log_walk import dump,meta
def take_book(f,n):
    k=f.path[n];i=shot(f,n)
    if getattr(i,'retake',''):return [i.retake]
    if getattr(i,'motion',''):return []
    if k in labfilm.notes:return [r[0].name for r in labfilm.notes[k]]
    if k in sequences.ANNOTATIONS:return [r.view.name for r in sequences.ANNOTATIONS[k] if hasattr(r.view,'name')]
    if k in cinema.PAGES:return [x.name for b in cinema.PAGES[k] for x in b]
    return []
def preserve(f,n):
    if f.key=='01A':
        if n==9:return False # idle gap in recording. Return to the route here.
        if n in (7,8,12):return True
    if f.key=='10C':return False
    if f.key=='10B' and n in (3,4):return True
    if f.key=='10' and n==6:return True
    left=take_book(f,n-1);right=take_book(f,n)
    return bool(left and right and left[-1]==right[0] and not left[-1].endswith('.png'))
def subtitle_text(i,k):
    if getattr(i,'steps',None):
        b=i.steps[k]
        return b.message
    return i.sub[k]
@dataclass
class Cut:
    begin:int
    length:int
    kind:str
    pos:int
    source:int=-1
    @property
    def end(self):return self.begin+self.length
class Plan:
    def __init__(self,f):
        self.f=f
        self.book=b=BOOK[f.key]
        b.check(len(f.path))
        self.starts={};self.events=[];self.labels=[];self.subs=[];self.windows=[]
        self.total=0
        self.start_extra=None; self.lesson_extra=0
        self.pivots=b.by_time()
        # Leave time for text and branches. In a continuous take, a chapter point
        # changes the index without covering a real mouse or menu with a cutaway.
        self.header=max(660,min(1050,round((6.6+len(b.columns)*.83+max(len(z)-1 for z in b.columns)*.93)*60)))
        self.add('map',0,self.header)
        self.labels.append((0,'本集路线'))
        self.subs.append((22,self.header-91,b.foot))
        last=0
        for n,k in enumerate(f.path):
            if n and any(e.pos==n for e in self.pivots):
                if not preserve(f,n):
                    self.add('move',n,156,last)
                    self.windows.append((self.total-130,self.total-36))
                last=n
            self.starts[n]=self.total
            it=shot(f,n)
            self.labels.append((self.total,it.heading))
            for m in range(len(it.sub)):
                if m and getattr(it,'steps',None) and it.steps[m].cut_in>=0:
                    self.labels.append((self.total+it.local[m],'重启后的解压复查'))
                line=subtitle_text(it,m)
                if line.strip():
                    self.subs.append((self.total+it.local[m]+(1 if m else 11),self.total+it.local[m+1]-1,line))
            self.add('film',n,it.frames)
            if f.key=='01A' and n==1:
                from repair_origins import FRAMES,clocklist
                self.start_extra=self.total;self.lesson_extra=FRAMES
                for a,b1,title,line in clocklist():
                    if title:self.labels.append((self.total+a,title))
                    self.subs.append((self.total+a+1,self.total+b1-1,line))
                self.add('origins',n,FRAMES)
        from returning import captions
        self.finish=self.total
        self.labels.append((self.total,'最后再检查一次' if f.key=='01A' else '接下来可以看'))
        for p,q,text in captions(f.no):self.subs.append((self.total+p,self.total+q,text))
        self.add('end',len(f.path)-1,f.ends)
        self.ratio=f.length/(self.total-self.lesson_extra)
        self.stops=b.art(self.starts)
        self.check()
    def add(self,kind,n,d,prev=-1):
        assert d>0
        self.events.append(Cut(self.total,d,kind,n,prev))
        self.total+=d
    def check(self):
        z=0
        for i in self.events:
            assert z==i.begin;z+=i.length
        assert z==self.total
        assert sum(it.length for it in self.events if it.kind=='origins')==self.lesson_extra
        assert [it.pos for it in self.events if it.kind=='film']==list(range(len(self.f.path)))
        assert sum(it.length for it in self.events if it.kind=='film')==self.f.length-self.f.intro-self.f.ends
        assert .898<self.ratio<=1,(self.f.key,self.ratio)
        p=-1
        for a,b,title in self.subs:
            assert a>=p and b>a and title and b<=self.total,(self.f.key,a,b,p,title)
            p=b
    def notes(self,folder):
        folder.mkdir(parents=True,exist_ok=True)
        meta(folder/'chapters.txt',self.labels,self.total)
        dump(folder/'text.srt',self.subs)
        (folder/'edit.json').write_text(json.dumps(dict(episode=self.f.key,frames=self.total,base=self.f.length,starts=self.starts,
            cuts=[vars(x) for x in self.events],chapters=self.labels,stops=[vars(x) for x in self.stops],links=self.book.links()),ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    for key in BOOK:
        p=Plan(start(key));print(key,p.total,round(p.ratio,3),len(p.windows),len(p.subs))
