"""Retain the approved local recordings once each, restoring the cut heads first.
The sound-effect clock follows each display/click, not the old video duration.
"""
from atlas_edit import *
from copy import copy
from tempfile import TemporaryDirectory
import trail_mix as tm,trail_credits as tc
def remix(p):
    key=p.f.key
    here=Path(os.environ['MAP'])
    cut=tm.load_edit(here/'trails.local.json')
    sheet=tc.read_sheet(here/'credits.local.json')
    tc.check_edit(sheet,cut)
    songs=cut['cuts'][key]
    rows=sheet[key]
    orig=duration(Path(os.environ['PREV'])/'分集'/p.f.file.name)
    gap=(p.total-p.lesson_extra-orig)/60
    assert gap>=0
    # A dark edit on a take ending mid-piece can open earlier. This leaves
    # original tails and crossfade lengths untouched.
    old=[x['duration'] for x in songs]
    for x in sorted(songs,key=lambda z:-z['sourceIn']):
        extra=min(gap,x['sourceIn']/x['speed'])
        x['sourceIn']=max(0,x['sourceIn']-extra*x['speed'])
        x['duration']+=extra;gap-=extra
    if gap>0:
        # One pass from the original audio, with pitch held fixed.
        mult=1+gap/sum(x['duration'] for x in songs)
        for x in songs:
            x['duration']*=mult;x['speed']/=mult
    shift=0
    for q,(x,r) in enumerate(zip(songs,rows)):
        x['start']+=shift
        for a in 'start','show':r[a]+=shift
        shift+=x['duration']-old[q]
        if q==0:r.update(layout='top',safe=[990,12,866,102])
        elif key=='01A':r.update(layout='strip',safe=[846,28,764,82])
        tc.Label(r)
        assert x['sourceIn']>=0 and .84<x['speed']<=1.06 and x['duration']>0
        assert r['show']+r['seconds']<p.total/60
    assert abs(shift*60+orig+p.lesson_extra-p.total)<.001
    # A lesson without a new music source holds the original score at one
    # source sample and continues at the next. Never loop a cue or its title.
    if p.lesson_extra:
        point=p.start_extra/60
        for x,r in zip(songs,rows):
            if x['start']>=point:
                x['start']+=p.lesson_extra/60
                for k in ('start','show'): r[k]+=p.lesson_extra/60
            elif x['start']+x['duration']>point:
                assert r['show']+r['seconds']<point
                x['hold']=[p.start_extra,p.lesson_extra]
    tc.check_edit(sheet,cut)
    return cut,sheet
def music(p,folder,force=False):
    cut,sheet=remix(p)
    f=copy(p.f)
    f.length=p.total;f.finish=p.finish
    f.intimes={x:p.starts[j] for j,x in enumerate(p.f.path)}
    f.points=[(v,'') for v in f.intimes.values()]
    f.prelude=0
    f.insert_foley=[]
    if p.lesson_extra:
        from repair_origins import fx
        f.insert_foley=[[k+p.start_extra,kind,gain] for k,kind,gain in fx()]
    plan=dict(edition=2,frames=p.total,actions=list(f.intimes.values()),finish=p.finish,tracks=cut['cuts'][f.key],hashes=[cut['inputs'][k['id']]['sha256'] for k in cut['cuts'][f.key]])
    if p.lesson_extra:plan['insert_foley']=f.insert_foley
    proof=folder/'mix.json';path=folder/'music.m4a'
    if path.is_file() and proof.is_file() and not force:
        prior=json.loads(proof.read_bytes())
        if prior['plan']==plan and tm.digest(path)==prior['sha256']:return path,sheet
    folder.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=folder,prefix='audio-') as tmp:
        tmp=Path(tmp)
        wave=tm.make_mix(f,cut,tmp)
        stage=tmp/'music.m4a'
        run('-i',wave,'-map_metadata','-1','-map','0:a:0','-c:a','aac','-ar','48000','-b:a','192k',stage)
        stage.replace(path)
    proof.write_text(json.dumps({'plan':plan,'sha256':tm.digest(path)},indent=2,ensure_ascii=False),encoding='utf8')
    return path,sheet
if __name__=='__main__':
    for k in sys.argv[1:]:
        p=Plan(start(k));f=story.select(k)
        dest=root()/k/'assembly'
        path,sheet=music(p,dest)
        print(k,path.name,[(i['title'],round(i['show'],2)) for i in sheet[k]])
