"""Score the Windows lab lessons with only the tracks pinned by the editor.
Files, recordings and owner-specific roots live outside the source tree.
The same cues drive the actual mix, the picture labels and the offline guide.
"""
from pathlib import Path
import json,os,sys,subprocess,hashlib,math,re,shutil
from tempfile import TemporaryDirectory
import numpy as np
import soundfile as sf
import trail_mix as tm,trail_credits as tc
from atlas_stage import root,out,duration,run

WORK=Path(os.environ['RET'])
TEMP=WORK/'windows-scores'
TEMP.mkdir(parents=True,exist_ok=True)
LIB=WORK/'adjunct.verified.local.json'
MUSIC=Path(os.environ.get('GUIDE_AUTHORIZED_AUDIO',WORK/'audio'))
# Rectangles here match empty spaces in the actual raw frames before type is drawn.
def slate(track,t=0,zone=None,style=None,seconds=5.,shift=.38):
    return dict(title=track['title'],artist=track['artist'],start=t,show=t+shift,seconds=seconds,
        layout=style or 'top',safe=zone or [990,12,866,102])
# Cue id, start and end in the film, in point in the original, fade windows and
# integrated LUFS of the music before adding foley.
def cues(key,length):
    if key=='01A':
        return [(8,299.10,504.1,.10,4.6,6.75,-23.3),
                (16,494.6,673.45,1.05,4.9,5.2,-23.1)]
    if key=='01B':
        return [(1,0,length,399.75-length,2.8,5.45,-23.0)]
    if key=='01C':
        from field_tools import build
        p=build()
        cross=next(e.first/60 for e in p.items if e.id=='extras')+.24
        return [(3,0,cross+3.86,206.59-(cross+3.86),1.8,3.81,-23.1),
                (4,cross,length,.72,2.74,3.64,-23.2)]
    if key=='01D':
        return [(2,0,length,.14,2.47,5.48,-23.1)]
    if key=='sample':
        return [(6,0,length,95.36,2.55,4.3,-23.45)]
    if key=='uninstall':
        # Let the first track resolve before the next song comes up.
        entrance=200.22
        return [(10,0,201.68,.02,.85,.58,-23.5),
                (7,entrance,length,242.04-(length-entrance),4.0,2.05,-24.35)]
    if key=='logclip':
        return [(9,0,length,137.33-length,3.9,4.6,-23.9)]
    raise KeyError(key)
def measure(samples):
    # Meter the real stereo mix, with gating, using only its audio stream.
    data=np.ascontiguousarray(samples,dtype='<f4')
    result=subprocess.run(['ffmpeg','-threads','1','-nostdin','-hide_banner','-nostats','-v','info','-f','f32le','-ar','48000','-ac','2','-i','-','-filter_threads','1','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=memoryview(data).cast('B'),check=True,capture_output=True)
    v=result.stderr.decode('utf8','replace')
    lufs,lra,peak=[float(i) for i in re.findall(r'(?:I:|Peak:|LRA:)\s+(-?[\d.]+)\s',v)[-3:]]
    return dict(LUFS=lufs,LRA=lra,dBTP=peak)
def plan(key,length):
    lib=json.loads(LIB.read_text('utf8'))
    labels=[]
    segments=[]
    for n,start,end,source,entry,exit,goal in cues(key,length):
        r=lib[n-1]
        assert r['id']==f'add{n:02}' and r['verifiedPcm']
        f=MUSIC/r['filename']
        if tm.digest(f)!=r['sha256']: raise ValueError('Audio file changed '+r['id'])
        assert source>=0 and end>start and end<=length+.001 and source+end-start<r['decoded']+.001
        if key=='01A':
            if n==8:
                label=slate(r,start,[1056,28,548,82],'strip',5.1,.26)
            else:
                label=slate(r,start,[1010,28,594,82],'strip',4.94,.12)
        elif key=='logclip':
            label=slate(r,start,[880,28,546,84],'strip',4.9,.42)
        elif key=='uninstall':
            label=slate(r,start,[960,16,888,92] if n==10 else [1020,24,573,90],'duo',5.1,.4)
        elif key=='01C' and n==4:
            label=slate(r,start,[1020,24,570,88],'duo',5.55,.3)
        else:label=slate(r,start,seconds=5.24,shift=.53)
        tc.Label(label)
        labels.append(label)
        segments.append(dict(id=r['id'],sha256=r['sha256'],sourceIn=source,duration=end-start,start=start,speed=1,fadeIn=entry,fadeOut=exit,target=goal,filename=r['filename']))
    return labels,segments
def extract(s):
    # libsndfile reads only the verified samples of the FLAC data stream.
    a=tm.decode(MUSIC/s['filename'],s)
    assert abs(len(a)-round(s['duration']*48000))<4
    # Gently narrow very large differences in otherwise quiet recordings over
    # several seconds. Never loop, invent notes, or raise silence.
    import musiccut
    step=4800
    n=len(a)//step
    mean=np.mean(np.square(a[:n*step].reshape(n,step*2)),axis=1,dtype=np.float64)
    curve=10*np.log10(np.maximum(mean,1e-9))
    high=float(np.percentile(curve,79))
    gain=np.clip((high-curve-3.4)*.46,0,5.45)*np.clip((curve+52)/20,0,1)
    # Ease in and out over about four seconds either side of a cut.
    kernel=np.hanning(79)
    gain=np.convolve(np.pad(gain,39,mode='edge'),kernel/kernel.sum(),'valid')
    for j in range(0,n,20):
        end=min(n,j+20)
        take=a[j*step:end*step]
        g=np.interp(np.arange(len(take),dtype=np.float32)/step+j,np.arange(n)+.5,gain)
        take*=np.power(10,g/20).astype(np.float32)[:,None]
    a[n*step:]*=10**(gain[-1]/20)
    musiccut.fade(a,s['fadeIn'],s['fadeOut'])
    stats=measure(a)
    factor=10**(min(s['target']-stats['LUFS'],-5.-stats['dBTP'])/20)
    a*=factor
    s['scale']=factor
    return a
def into(pcm,tracks):
    for info in tracks:
        a=extract(info)
        k=round(info['start']*48000)
        end=min(len(pcm),k+len(a))
        pcm[k:end]+=a[:end-k]
        del a
def verify_level(pcm):
    assert np.isfinite(pcm).all() and float(np.max(np.abs(pcm)))<.94
    meter=measure(pcm)
    if not (-25.6<meter['LUFS']<-19.7 and meter['dBTP'] < -1.3): raise ValueError(meter)
    return meter
def safe_track(t):
    return {k:v for k,v in t.items() if k not in ['filename']}
def finish(target,seq,mix,chapters,prog,key,p,rows,tracks,meter,original):
    """Copy untouched streams, rerender only label GOPs, and verify the finished media."""
    from atlas_episode import verify
    folder=target.parent
    staged=folder/'sync.mp4'
    run('-f','concat','-safe','1','-auto_convert','0','-i',seq,'-i',mix,'-f','ffmetadata','-i',chapters,
        '-map','0:v:0','-map','1:a:0','-map_chapters','2','-map_metadata','2','-video_track_timescale','15360',
        '-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',staged)
    verify(staged,p,False)
    proof={key:rows}
    sheet=folder/'slates.json'
    sheet.write_text(json.dumps(proof,ensure_ascii=False,indent=2),'utf8')
    tc.read_sheet(sheet)
    report=tc.credit(staged,target,proof,key,high_quality=True)
    verify(target,p,True)
    # The muxed AAC is also metered, independently of the source mix.
    v=subprocess.run(['ffmpeg','-nostdin','-loglevel','info','-nostats','-i',target,'-map','0:a:0','-filter_threads','1','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],check=True,capture_output=True).stderr.decode('utf8','replace')
    lufs,lra,pk=[float(i) for i in re.findall(r'(?:I:|Peak:|LRA:)\s+(-?[\d.]+)\s',v)[-3:]]
    assert pk< -1.0 and abs(lufs-meter['LUFS'])<.85
    if key=='01A':
        info=dict(episode=key,filename=original.name,frames=p.total,base=p.f.length,
                  length=p.total/60,chapters=len(p.labels),subtitles=len(p.subs))
    else:
        info=dict(episode=p.key,filename=original.name,length=p.total/60,frames=p.total,
                  base=p.total,chapters=len(p.labels),subtitles=(prog/'text.srt').read_text('utf-8-sig').count(' --> '))
        assert info['subtitles']>=3 and info['chapters']>=3
    assert len(rows)==len(tracks)
    assert len({t['sha256'] for t in tracks})==len(rows)
    for t,l in zip(tracks,rows):assert abs(t['start']-l['start'])<.01
    digest=tm.digest(target)
    info.update(credit=rows,sha256=digest,mastering=dict(meter=meter,AAC=dict(LUFS=lufs,LRA=lra,dBTP=pk),
        tracks=list(map(safe_track,tracks)),labels=report['labels'],version='player-examples-3'))
    report_file=TEMP/(key+'.json')
    report_file.write_text(json.dumps(info,indent=2,ensure_ascii=False),'utf8')
    sub=original.with_suffix('.srt') if key in ('sample','uninstall','logclip') else out()/'分集字幕'/(original.stem+'.srt')
    sub.parent.mkdir(parents=True,exist_ok=True)
    temp_sub=sub.with_suffix('.pending.srt')
    shutil.copyfile(prog/'text.srt',temp_sub)
    target.replace(original)
    temp_sub.replace(sub)
    shutil.copyfile(report_file,prog/'verified.json')
    print('DELIVERED',key,original.name,lufs,pk,digest[:16],flush=True)
def make(key):
    if key=='01A':
        import atlas_episode,atlas_music
        from copy import copy
        f=atlas_episode.start(key);p=atlas_episode.Plan(f)
        folder=root()/key/'assembly'
        p.notes(folder)
        listing=atlas_episode.listing(p,folder)
        cut,labels=atlas_music.remix(p)
        songs=cut['cuts'][key]
        labels=labels[key]
        extras,tracks=plan(key,p.total/60)
        # The earlier narration-free edit paused a song mid-piece. The expanded
        # edition assigns new, contiguous songs to that region, each used once.
        head=songs[0]
        head.pop('hold',None)
        head['sourceIn']+=head['duration']-305.2
        head['duration']=305.2
        head['fadeOut']=5.25
        labels[1].update(layout='duo',safe=[1098,24,514,88])
        labels[2].update(layout='strip',safe=[1044,28,566,82])
        allrows=[labels[0]]+extras+labels[1:]
        for e in allrows:tc.Label(e)
        for song in songs:song['sha256']=cut['inputs'][song['id']]['sha256']
        alltracks=[songs[0]]+tracks+songs[1:]
        v=copy(f);v.length=p.total;v.finish=p.finish
        v.intimes={x:p.starts[j] for j,x in enumerate(f.path)}
        v.points=[(t,'') for t in v.intimes.values()]
        v.prelude=0
        from repair_origins import fx
        v.insert_foley=[[k+p.start_extra,kind,gain] for k,kind,gain in fx()]
        original=out()/'分集'/f.file.name
    else:
        if key=='01B':from field_protection import build
        elif key=='01C':from field_tools import build
        elif key=='01D':from field_scan import build
        elif key=='sample':from finder_take import build
        else:raise ValueError(key)
        p=build();folder=p.folder
        assert (folder/'field.ffconcat').is_file()
        listing=folder/'field.ffconcat'
        allrows,tracks=plan(key,p.total/60);alltracks=tracks
        original=out()/('分镜样片' if key=='sample' else '分集')/(p.key+'-'+p.file+'.mp4')
    print(key,[(e['title'],e['start'],tc.Label(e).roi) for e in allrows],flush=True)
    with TemporaryDirectory(prefix='remaster-'+key+'-',dir=TEMP) as tmp:
        stage=Path(tmp)
        if key=='01A':
            raw=tm.make_mix(v,cut,stage)
        else:
            raw=stage/'effects.wav';p.sound(raw)
        pcm,sr=sf.read(raw,dtype='float32',always_2d=True)
        assert sr==48000 and pcm.shape==(p.total*800,2)
        into(pcm,tracks)
        meter=verify_level(pcm)
        print(key,meter,flush=True)
        mixed=stage/'lab.wav'
        sf.write(mixed,pcm,48000,'PCM_24')
        del pcm
        finish(stage/'review.mp4',listing,mixed,folder/'chapters.txt',folder,key,p,allrows,alltracks,meter,original)
if __name__=='__main__':
    for key in sys.argv[1:]:make(key)
