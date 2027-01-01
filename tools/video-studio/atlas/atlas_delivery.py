"""Export masters from retained captures without recording a screen or accessing a service.
Use --field for revised stand-alone Windows chapters, --route for existing lessons,
--shots 0,3 for named regular scenes. Only a successful mix replaces a local movie.
"""
from pathlib import Path
import sys,os,importlib,json,subprocess,time,hashlib,argparse
import pulse_qc as pc
from atlas_stage import root, out
import trail_credits as tc
FIELD={'01B':'field_protection','01C':'field_tools','01D':'field_scan','sample':'finder_take'}

def parts(seq):
    return ['map']+[e.id for e in seq.items if e.first in {a for a,t in seq.labels}]+['end']
def roll(key,how='route',shots='',audit=True):
    print('START',key,how,shots,flush=True)
    t0=time.monotonic()
    if key=='00':
        import atlas_zero
        atlas_zero.export(True)
    elif key in FIELD:
        import field_score
        p=importlib.import_module(FIELD[key]).build()
        if how=='field':chosen=parts(p)
        elif how=='route':chosen=['map']
        else:chosen=shots.split(',') if shots else []
        assert set(chosen)<=set(parts(p)),(chosen,parts(p))
        p.render(chosen+['index'])
        field_score.make(key)
    else:
        import atlas_episode as ep
        f=ep.start(key)
        p=ep.Plan(f)
        folder=root()/key/'assembly'
        p.notes(folder)
        if shots:
            indices=range(len(f.path)) if shots=='all' else list(map(int,shots.split(',')))
            for n in indices:ep.render(f,n,force=True)
        if how not in ('mix','body'):
            ep.links(p,folder,{'map','move'} if how!='full' else True)
        if key=='01A':
            import field_score
            field_score.make(key)
        else:
            ep.assemble(p,folder,True)
    if audit:
        pc.audit(key,'after',True)
        src=pc.base/'previous'/pc.film(key).name
        if src.exists() and how=='route' and not shots:
            assert tc.audio_hash(src)==tc.audio_hash(pc.film(key)),key+' AAC stream changed'
    print('FINISHED',key,round(time.monotonic()-t0,1),flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('units',nargs='+')
    cli.add_argument('--mode',choices=('route','field','mix','full','body'),default='route')
    cli.add_argument('--shots',default='')
    cli.add_argument('--skip-qc',action='store_true')
    args=cli.parse_args()
    for key in args.units:
        roll(key,args.mode,args.shots,not args.skip_qc)
