"""Optional excerpts use the same captures, reviewed copy and frame clock as the lessons."""
from __future__ import annotations
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import sys, os, shutil, re, json, hashlib
import quiet
import numpy as np
import soundfile as sf
import field_score as mix
from atlas_links import (at, small, start, shot, surface, view, Route, writer, duration, endlinks,
                         root, out, Rush, expose, cutfile, subtitle_text, meta, dump)
from route_motion import Stop

WORK = Path(os.environ['RET'])
FOLDER = out()/'分镜样片'
ORIGINAL = WORK/'pulse-check'/'previous'/'excerpts'
UNINSTALL = '01A-卸载示例与重启复查'
LOGS = '从启动器找到游戏日志'
EARLIER = ['01A-卸载和重启复查-指针与提示框修订','01A-原轨迹慢放-卸载与重启复查']

def preserve_previous():
    ORIGINAL.mkdir(parents=True,exist_ok=True)
    for stem in EARLIER + [LOGS]:
        for suffix in ('.mp4','.srt'):
            src = FOLDER / (stem+suffix)
            dst = ORIGINAL / src.name
            if not src.exists() or dst.exists():continue
            # Copy instead of linking so later in-place edits cannot change the archived examples.
            shutil.copy2(src,dst)
            assert mix.tm.digest(src)==mix.tm.digest(dst)

def encode(dst,count,fn):
    tmp = dst.with_suffix('.recording.mp4')
    if tmp.is_file():tmp.unlink()
    b,s,c = surface()
    o=writer(tmp,3,'16','veryfast')
    try:
        for j in range(count):
            fn(j,b,c)
            o.stdin.write(b.data)
    finally:
        o.stdin.close()
        result=o.wait()
    assert result==0 and duration(tmp)==count
    tmp.replace(dst)

def make_mix(plan, files, raw):
    folder=plan.folder
    seq=folder/'clips.ffconcat'
    listing=['ffconcat version 1.0']
    assert sum(n for _,n in files)==plan.total
    for path,n in files:
        assert duration(path)==n
        local=folder/('clip-'+str(len(listing)).zfill(3)+'.mp4')
        if local.exists() and not local.samefile(path):
            if not re.fullmatch(r'clip-\d{3}\.mp4',local.name) or local.is_symlink():raise ValueError(local)
            local.unlink()
        if not local.exists():os.link(path,local)
        listing.extend(["file '"+local.name+"'",f'duration {n/60:.12f}'])
    seq.write_text('\n'.join(listing)+'\n','utf8')
    meta(folder/'chapters.txt',plan.labels,plan.total)
    dump(folder/'text.srt',plan.subs)
    rows,tracks=mix.plan(plan.key,plan.total/60)
    with TemporaryDirectory(prefix='mix-',dir=folder) as stage:
        stage=Path(stage)
        pcm,sr=sf.read(raw,dtype='float32',always_2d=True)
        assert sr==48000 and pcm.shape==(plan.total*800,2)
        mix.into(pcm,tracks)
        meter=mix.verify_level(pcm)
        print(plan.key,meter,flush=True)
        mixed=stage/'score.wav'
        sf.write(mixed,pcm,sr,'PCM_24')
        del pcm
        mix.finish(stage/'tested.mp4',seq,mixed,folder/'chapters.txt',folder,plan.key,
                   plan,rows,tracks,meter, FOLDER/(plan.title+'.mp4'))

def logs():
    from log_walk import Walk,fx
    preserve_previous()
    folder=WORK/'standalone-logs'/'assembly'
    folder.mkdir(exist_ok=True,parents=True)
    p=Walk()
    plan=SimpleNamespace(key='logclip',title=LOGS,folder=folder,labels=p.chapters,subs=p.subs,total=p.frames)
    try:
        file=WORK/'walk-cards-b'/'clip.mp4'
        if not file.is_file():
            file=folder/'silent.mp4'
            encode(file,p.frames,lambda i,b,c:p.draw(c,i))
        effects=folder/'effects.wav'
        fx(effects, Path(os.environ['MAP']), p)
    finally:p.close()
    make_mix(plan,[(file,plan.total)],effects)

class Uninstall:
    def __init__(self):
        self.key='uninstall'
        self.title=UNINSTALL
        self.folder=WORK/'standalone-uninstall'/'assembly'
        self.folder.mkdir(exist_ok=True,parents=True)
        self.f=f=start('01A')
        self.enter=810
        self.labels=[(0,'用三个例子学会找卸载入口')]
        self.items=[]
        self.advice='以两款压缩软件和一款浏览器为例。先留好自己的资料，只卸载确定不用的程序。'
        self.subs=[(0,self.enter-28,self.advice)]
        self.offset={}
        self.files=[]
        t=self.enter
        for pos in range(5,10):
            i=shot(f,pos)
            self.offset[pos]=t
            self.labels.append((t,i.heading))
            for j in range(len(i.sub)):
                if j and i.steps[j].cut_in>=0:
                    self.labels.append((t+i.local[j],'重启后试用系统自带解压'))
                msg=subtitle_text(i,j)
                if msg.strip():self.subs.append((t+i.local[j]+(1 if j else 11),t+i.local[j+1]-1,msg))
            self.files.append((cutfile(f,pos),i.frames))
            t+=i.frames
        from returning import captions
        self.finish=t
        self.labels.append((t,'换一个程序也能这样找'))
        for x,y,z in captions(f.no):self.subs.append((t+x,t+y,z))
        self.total=t+f.ends
        assert all(0<=a<b<=self.total and m for a,b,m in self.subs)
        assert all(a[1]<=b[0] for a,b in zip(self.subs,self.subs[1:]))
        self.route=None
        self.v=None
    def prepare(self):
        data=[
            ('app',0,0,'从应用列表开始','名称要完整',5,4),
            ('zip',1,-.5,'压缩软件','360 压缩和好压',6,5),
            ('web',1,.5,'浏览器','先保留自己的书签',8,5),
            ('list',2,0,'卸完看菜单','用手头的 ZIP 检查',9,2),
            ('restart',3,0,'重启后复查','试试系统自带解压',9,16)]
        frames={};stops=[]
        for key,col,lane,name,note,n,j in data:
            i=shot(self.f,n)
            t=(i.local[j]+i.local[j+1])//2
            frames[key]=small(at(self.f,n,t),view(self.f,n))
            stamp=round((self.offset[n]+(i.local[11] if key=='restart' else 0))/60)
            stops.append(Stop(key,col,lane,name,note,f'{stamp//60:02}:{stamp%60:02}',1 if lane>0 else 0))
        self.route=Route('01A','卸载按钮，为什么总找不到？',stops,
                     [('app','zip'),('app','web'),('zip','list'),('web','list'),('list','restart')],
                     frames,tag=' ',advice=self.advice)
        self.route.panels={'app':view(self.f,5)}
        self.first=at(self.f,5,0)
    def opening(self,j,b,c):
        if self.route is None:self.prepare()
        self.route.paint(c,j/60,self.enter/60,into=self.first)
    def ending(self,j,b,c):
        if self.v is None:
            self.v=Rush("footage/"+self.f.scene+".mp4")
            self.last=at(self.f,9,shot(self.f,9).frames-1)
            self.flat=self.last.toarray()
        endlinks(c,self.f,j,self.v)
        if j<35:expose(c,b,'sketch',self.flat,self.last,j,35,self.f.no)
    def close(self):
        if self.v is not None:self.v.close()
        self.v=None

def deliver():
    preserve_previous()
    from field_cinema import Sequence
    p=Uninstall()
    intro=p.folder/'start.mp4';end=p.folder/'end.mp4'
    for n,(path,frames) in enumerate(p.files,5):
        # A freshly rerendered frame and the transcript must describe the same moment.
        if path.with_suffix('.assembling.mp4').exists():
            raise RuntimeError('Wait for the full lesson cut '+str(n))
        if not path.is_file():
            from atlas_stage import render
            render(p.f,n)
    try:
        encode(intro,p.enter,p.opening)
        encode(end,p.f.ends,p.ending)
    finally:p.close()
    effects=p.folder/'effects.wav'
    Sequence.sound(p,effects)
    make_mix(p,[(intro,p.enter),*p.files,(end,p.f.ends)],effects)

if __name__=='__main__':
    for task in sys.argv[1:]:
        {'logs':logs,'uninstall':deliver,'preserve':preserve_previous}[task]()
