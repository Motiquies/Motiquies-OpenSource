"""Non-rendering audit. Draw one detached frame per subtitle cue in the editor.

    python -B -X utf8 pc_guide_check.py

No full episode rendering, guest interaction, audio or source modification.
"""
from pathlib import Path
import json
import os
import unicodedata

import atlas_edit as ae
import cv2
import numpy as np

import pc_guide
import pc_guide_scenes as scenes
import continuity as co

SOURCE_FRAMES = {'01': 16498, '02': 19765, '02B': 33531, '03': 9656, '04': 9569}
BURNED = ('名称用 Motiquies 3.5.0', '名称用 Motiquies 3.5.1', '写着 PCL 的窗口', 'Prism')
HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get('RET', str(HERE.parents[2]))) / 'pc-review'


def source_checks():
    # Ensure the list is stable and the red error actually appears inside
    # the recommended frame, not the blue desktop directly underneath.
    samples = {}
    for name, region, pts in (
        ('rchoose', (861,371,256,53), (4.9,5.6,8.83)),
        ('rcpclopen', (526,729,454,30), (9.2,9.61,12.65,14.03,14.5)),
    ):
        v=cv2.VideoCapture(str(HERE/'reels'/(name+'.mp4')))
        assert v.isOpened(),name
        x,y,w,h=region
        buf=[]
        try:
            for sec in pts:
                v.set(1,round(sec*v.get(5)))
                ok,im=v.read()
                assert ok,(name,sec)
                buf.append(im[y:y+h,x:x+w].copy())
        finally:
            v.release()
        if name=='rchoose':
            ds=[round(cv2.absdiff(im,buf[-1]).mean(),3) for im in buf]
            assert ds[1] < 4 and ds[0] > ds[1],ds
            samples[name]={'times':pts,'absolute_difference_to_last':ds}
        else:
            hits=[]
            for im in buf:
                b,g,r=cv2.split(im)
                hits.append(int(((r>195)&(b<125)&(g<165)).sum()))
            assert min(hits[1:4])>5500 and max(hits[0],hits[-1])<500,hits
            samples[name]={'times':pts,'alert_red_pixels':hits}
    assert co.change((4,11,1,0)).end>=8.8
    assert co.change((5,3,1,0)).rect==(526,729,454,30)
    assert co.change((5,10,1,0)).rect==(1105,702,237,65)
    return samples


def run():
    OUT.mkdir(exist_ok=True)
    cv2.setNumThreads(1)
    pc_guide.install()
    pc_guide.install()
    result={'evidence':source_checks(),'episodes':{}}
    b,s,c=ae.surface()
    for ep in pc_guide.ROUTES:
        f=ae.start(ep)
        before=ae.Plan(f)
        data={'plan_frames':before.total,'shots':len(f.path),'cue_samples':0,'captions':[]}
        total=0
        peak=0
        for n,key in enumerate(f.path):
            i=ae.shot(f,n)
            rendered=scenes.resolve(i)
            assert i.local[0]==0 and i.local[-1]==i.frames and sum(i.durs)==i.frames
            assert len(i.sub)==len(i.durs)
            assert not any(bad in ' '.join([i.heading,*i.keys,*i.sub]) for bad in BURNED),(ep,n)
            total+=i.frames
            pl=ae.story.Trail(i,ae.ITEMS,ae.G)
            try:
                for j,(text,d) in enumerate(zip(i.sub,i.durs)):
                    assert text==ae.subtitle_text(i,j),(ep,n,j)
                    pos=i.local[j]+round(.58*d)
                    if not pc_guide.draw(pl,b,c,pos):
                        pl.draw(b,c,pos)
                    px=b[40:1060:20,40:1880:20,:3]
                    assert np.std(px)>8,(ep,n,j)
                    chars=sum(.54 if unicodedata.east_asian_width(w)=='Na' else 1 for w in text)
                    peak=max(peak,chars*60/(d-14))
                    data['captions'].append({'shot':n,'key':key,'cue':j,
                        'begin':before.starts[n]+i.local[j],'frames':d,
                        'title':i.heading,'text':text,'custom':rendered.__name__ if rendered else None})
                    data['cue_samples']+=1
            finally:
                pl.close()
        assert total==SOURCE_FRAMES[ep],(ep,total)
        data['source_frames']=total
        data['max_reading_units_per_second']=round(peak,2)
        result['episodes'][ep]=data
        print(ep,total,before.total,data['cue_samples'],round(peak,2),flush=True)
    (OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(result['evidence'],flush=True)


if __name__=='__main__':
    run()
