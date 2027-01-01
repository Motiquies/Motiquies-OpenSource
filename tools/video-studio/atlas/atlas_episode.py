"""Output the synchronized card films to a new versioned directory, with chapters."""
from atlas_links import *
from atlas_music import music
import subprocess, shutil, tempfile
import trail_credits as tc

def itemfile(p,work,e):
    return cutfile(p.f,e.pos) if e.kind=='film' else movie(work,e)

def listing(p,work):
    seq=['ffconcat version 1.0']
    extradata=None
    for ev in p.events:
        path=itemfile(p,work,ev)
        v,_,_=tc.describe(path)
        assert int(v['nb_frames'])==ev.length,path
        if not extradata:extradata=v['extradata_hash']
        if extradata!=v['extradata_hash']:raise RuntimeError('Different AVC sequence header in '+path.name)
        seq.extend(["file '"+path.relative_to(work.parent).as_posix()+"'",f'duration {ev.length/60:.10f}'])
    name=work.parent/'parts.ffconcat'
    name.write_text('\n'.join(seq)+'\n','ascii',newline='\n')
    return name
def verify(path,p,decode=True):
    result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',path]))
    v,a,*_=result['streams']
    assert (v['width'],v['height'],v['avg_frame_rate'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1','60/1',p.total),v
    assert a['codec_type']=='audio' and int(a['sample_rate'])==48000 and a['channels']==2
    assert abs(float(a['duration'])-p.total/60)<.032, a
    c=result['chapters']
    assert len(c)==len(p.labels)
    for row,(tick,title) in zip(c,p.labels):
        assert abs(float(row['start_time'])-tick/60)<.002 and row['tags']['title']==title,(row,title)
    if decode:subprocess.run(['ffmpeg','-v','error','-nostdin','-xerror','-threads','3','-i',path,'-map','0:v','-map','0:a','-f','null','-'],check=True)
def assemble(p,work,force=False):
    key=p.f.key
    final=out()/'分集'/p.f.file.name
    caption=out()/'分集字幕'/p.f.sub.name
    for x in [final,caption]:
        x.parent.mkdir(exist_ok=True,parents=True)
    if (final.exists() or caption.exists()) and not force:
        verify(final,p,False)
        assert (work/'text.srt').read_bytes()==caption.read_bytes()
        return
    p.notes(work)
    mix,rows=music(p,work)
    seq=listing(p,work)
    print(key,'assembly',p.total,'frames',flush=True)
    with tempfile.TemporaryDirectory(prefix='assemble-',dir=work) as d:
        d=Path(d)
        tmp=d/'clock.mp4';q=d/'checked.mp4'
        run('-f','concat','-safe','1','-auto_convert','0','-i',seq,'-i',mix,'-f','ffmetadata','-i',work/'chapters.txt',
            '-map','0:v:0','-map','1:a:0','-map_chapters','2','-c','copy','-movflags','+faststart',tmp)
        verify(tmp,p,False)
        tc.credit(tmp,q,rows,key,high_quality=True)
        print(key,'checking chapter marks, frames and full audio',flush=True)
        verify(q,p,True)
        here=dict(episode=key,frames=p.total,base=p.f.length,chapters=len(p.labels),subtitles=len(p.subs),
            length=p.total/60,credit=rows[key],filename=final.name,
            sha256=hashlib.sha256())
        with q.open('rb') as stream:
            for b in iter(lambda:stream.read(8388608),b''):here['sha256'].update(b)
        here['sha256']=here['sha256'].hexdigest()
        proof=work/'verified.json'
        proof.write_text(json.dumps(here,indent=2,ensure_ascii=False),encoding='utf8')
        q.replace(final)
        shutil.copyfile(work/'text.srt',caption)
        print('VERIFIED',key,final.name,here['sha256'][:16],flush=True)
def publish_local(key,ops=('shots','links','assemble')):
    f=start(key);p=Plan(f)
    folder=root()/key/'assembly'
    p.notes(folder)
    if 'shots' in ops:
        for n in range(len(f.path)):render(f,n,force='reshot' in ops)
    if 'links' in ops:links(p,folder,'relink' in ops)
    if 'assemble' in ops:assemble(p,folder,'recut' in ops)
if __name__=='__main__':
    keys=sys.argv[1:]
    flags=[x[2:] for x in keys if x.startswith('--')]
    for key in keys:
        if not key.startswith('--'):
            publish_local(key,flags or ('shots','links','assemble'))
