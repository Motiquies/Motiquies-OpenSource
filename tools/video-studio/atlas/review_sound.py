"""Re-time previously approved user-supplied sources. Music files do not ship with code."""
from pathlib import Path
import json,copy,os,subprocess
from tempfile import TemporaryDirectory
import quiet
from trail_plan import FILMS

def stage(key,oldn,mapping,edition=''):
    import trail_credits as tc,trail_mix as tm
    plan=tm.load_edit(mapping/'trails.local.json')
    sheet=tc.read_sheet(mapping/'credits.local.json')
    tc.check_edit(sheet,plan)
    f=FILMS[key]
    gap=(f.length-oldn)/60.0
    if not gap:raise ValueError('Re-use the exact audio instead')
    parts=plan['cuts'][key]
    e=parts[0]
    assert len(parts)>0 and e['speed']==1 and e['sourceIn']>=gap
    e['sourceIn']=round(e['sourceIn']-gap,6)
    e['duration']=round(e['duration']+gap,6)
    for k in parts[1:]:k['start']=round(k['start']+gap,6)
    for k in sheet[key][1:]:
        for prop in ('start','show'):k[prop]=round(k[prop]+gap,6)
    tc.check_edit(sheet,plan)
    if key=='01A' and edition.startswith('-atlas'):
        # Screen moved lower than in the older composition. Reserve the open header span.
        for e in sheet[key]:
            e.update(layout='strip',safe=[846,28,764,82])
            tc.Label(e)
    # A cue may only occur once in this edition.
    if len({plan['inputs'][z['id']]['sha256'] for d in plan['cuts'].values() for z in d})!=sum(map(len,plan['cuts'].values())):
        raise ValueError('repeated title')
    work=Path('parts/series')
    out=work/(key+edition+'-score.m4a')
    proof=Path('proof')/(key+edition+'-edit.json')
    notes=dict(frames=f.length,clips=parts,credit=sheet[key])
    if out.is_file() and proof.is_file():
        prior=json.loads(proof.read_bytes())
        if notes==prior['notes'] and tm.digest(out)==prior['sha256']:return out,sheet
        raise ValueError('Track already used with another edit')
    with TemporaryDirectory(dir=work,prefix='score-') as path:
        temp=Path(path)
        wav=tm.make_mix(f,plan,temp)
        m4a=temp/'score.m4a'
        tm.run('-n','-i',wav,'-map','0:a:0','-map_metadata','-1','-c:a','aac','-ar','48000','-b:a','192k',m4a)
        m4a.rename(out)
    proof.write_text(json.dumps({'notes':notes,'sha256':tm.digest(out)},indent=2,ensure_ascii=False),encoding='utf-8')
    return out,sheet

if __name__=='__main__':
    import sys
    name=sys.argv[1]
    path,rows=stage(name,int(sys.argv[2]),Path(os.environ['MAP']))
    print('Score ready',path,[(a['title'],a['show']) for a in rows[name]],flush=True)
