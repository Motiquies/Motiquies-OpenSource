"""Shot-by-shot production cache. Each source action runs its full recorded time map.
The camera can leave a card, never jump across a click or a confirmation.
"""
from pathlib import Path
import os,sys,subprocess,json,time,hashlib
import quiet,trail_story as story
from trail_plan import G,ITEMS,section
from render import writer
from pen import surface
from shore import native
import cv2
def root():
    return Path(os.environ.get('RET','proof'))/'card-film'
def out():
    return Path(os.environ.get('ROUTE',str(Path(os.environ.get('DEL','review')).parent/'入门指南-路线卡片版')))
def start(key):
    f=story.activate(key)
    return f
def duration(p):
    return int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',p]).strip())
def run(*args):
    subprocess.run(['ffmpeg','-v','error','-nostdin','-n',*args],check=True)
def score(f):
    from review_sound import stage
    import trail_credits as tc
    existing=Path(os.environ['PREV'])/'分集'/f.file.name
    folder=Path(os.environ['MAP'])
    oldn=duration(existing)
    if oldn==f.length:return existing,tc.read_sheet(folder/'credits.local.json')
    return stage(f.key,oldn,folder,'-atlas-'+str(f.length))
def shot(f,n):
    ch,k=f.path[n];return section(f,G[ch][k])
def cutfile(f,n):
    return root()/f.key/f'{n:02d}.mp4'
def doframe(p,b,c,j):
    # Start an animated diagram already rising on the sheet. Never seek or skip
    # any time from an operation, a running computer or phone recording.
    if (getattr(p.i,'motion','')=='compare' or (getattr(p.i,'interlude','') and getattr(p.i,'episode','') not in ('10','10A','10B','10C','13','13A'))) and j<100:
        j=round(j+51*(1.-j/100.)**1.62)
    p.draw(b,c,j)
def render(f,n,force=False):
    dst=cutfile(f,n);dst.parent.mkdir(parents=True,exist_ok=True)
    i=shot(f,n)
    if dst.is_file() and not force:
        assert duration(dst)==i.frames
        return dst
    tmp=dst.with_suffix('.assembling.mp4')
    if tmp.exists():tmp.unlink()
    p=story.Trail(i,ITEMS,G)
    b,s,c=surface()
    st=time.monotonic();o=writer(tmp,int(os.environ.get('MQ_THREADS','3')),'16','veryfast')
    try:
        for j in range(i.frames):
            doframe(p,b,c,j)
            o.stdin.write(b.data)
            if j and j%1200==0:print(f.key,n,j,i.frames,round(j/(time.monotonic()-st),1),'fps',flush=True)
    finally:
        o.stdin.close();p.close()
        code=o.wait()
    assert code==0 and duration(tmp)==i.frames
    tmp.replace(dst)
    print(f.key,n,i.title,i.frames,f'{time.monotonic()-st:.1f}s',flush=True)
    return dst
def sample(f,a,b,base_name,subsegs=()):
    from log_walk import dump,meta
    from atlas_edit import subtitle_text
    src,credits=score(f)
    work=root()/f.key
    target=out()/'分镜样片';target.mkdir(exist_ok=True,parents=True)
    final=target/(base_name+'.mp4')
    if final.is_file():raise FileExistsError(final)
    listing=work/f'{a}-{b}.txt';chmeta=work/f'{a}-{b}-meta.txt';wav=work/f'{a}-{b}.m4a'
    filenames=[];chaps=[];subs=[];elapsed=0
    for n in range(a,b):
        i=shot(f,n)
        chunk=render(f,n)
        filenames.extend(["file '"+chunk.name+"'",f'duration {i.frames/60:.10f}'])
        chaps.append((elapsed,i.heading))
        for k,msg in enumerate(i.sub):
            if k and getattr(i,'steps',None) and i.steps[k].cut_in>=0:
                chaps.append((elapsed+i.local[k],'重启后的解压复查'))
            line=subtitle_text(i,k)
            if line.strip():subs.append((elapsed+i.local[k]+(1 if k else 11),elapsed+i.local[k+1]-1,line))
        elapsed+=i.frames
    listing.write_text('\n'.join(filenames)+'\n','utf8');meta(chmeta,chaps,elapsed)
    st=f.intimes[f.path[a]]/60
    if wav.exists():wav.unlink()
    dur=elapsed/60
    run('-ss',f'{st:.6f}','-i',src,'-t',f'{dur:.6f}','-vn','-af',f'afade=t=in:st=0:d=1,afade=t=out:st={dur-2.2:.4f}:d=2.2','-c:a','aac','-b:a','192k',wav)
    temp=work/f'{a}-{b}-plain.mp4'
    if temp.exists():temp.unlink()
    run('-f','concat','-safe','1','-auto_convert','0','-i',listing,'-i',wav,'-f','ffmetadata','-i',chmeta,'-map','0:v','-map','1:a','-map_chapters','2','-c','copy','-movflags','+faststart',temp)
    assert duration(temp)==elapsed
    # The first cue in the excerpt may start mid-track; keep its credit visible too.
    import copy,trail_credits as tc
    cs=copy.deepcopy(credits)
    original=cs[f.key]
    portion=[]
    for j,row in enumerate(original):
        end=original[j+1]['start'] if j+1<len(original) else f.length/60
        if end-st<4 or row['start']>=st+dur-5:continue
        r=dict(row);r['start']=max(0,row['start']-st);r['show']=max(.4,row['show']-st)
        portion.append(r)
    cs[f.key]=portion
    check=work/f'{a}-{b}-checked.mp4'
    if check.exists():check.unlink()
    tc.credit(temp,check,cs,f.key,high_quality=True)
    assert duration(check)==elapsed
    subprocess.run(['ffmpeg','-xerror','-v','error','-threads','3','-i',check,'-f','null','-'],check=True)
    check.rename(final)
    dump(final.with_suffix('.srt'),subs)
    print('checked',final,elapsed,chaps,flush=True)
if __name__=='__main__':
    f=start(sys.argv[1])
    for z in sys.argv[2:]:
        if z=='sample':
            from example_reel import deliver
            deliver()
        elif z=='score':
            a,s=score(f);print(a,[(k['show'],k['title']) for k in s[f.key]],flush=True)
        elif z=='all':
            for n in range(len(f.path)):render(f,n)
        else:
            a,b=(map(int,z.split(':')) if ':' in z else (int(z),int(z)+1))
            for n in range(a,b):render(f,n)
