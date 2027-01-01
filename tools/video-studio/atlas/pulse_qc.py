from atlas_stage import root,out
from pathlib import Path
import sys,subprocess as sp,json,numpy as np
base=root().parent/'pulse-check'
def film(key):
    if key=='sample':return out()/'分镜样片'/'01D-弹窗定位实拍.mp4'
    return next((out()/'分集').glob(key+'-*.mp4'))
def allunits():
    return sorted([f.stem.split('-')[0] for f in (out()/'分集').glob('*.mp4')])+['sample']
def band(path,begin,seconds):
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-ss',str(begin),'-i',str(path),'-t',str(seconds),'-map','0:v:0','-filter_threads','1','-vf','crop=1920:552:0:324,scale=160:46:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','-']
    raw=np.frombuffer(sp.check_output(cmd),dtype=np.uint8).reshape(-1,46,160)
    assert abs(len(raw)-seconds*60)<=1,(len(raw),seconds)
    return raw
def stats(arr):
    # A broad high-contrast band along the bottom. Spatial median suppresses isolated moving edges.
    sample=arr[:,40:44,1:-1].astype('float32')
    dy=np.median(np.diff(sample,axis=0),axis=(1,2))
    y=sample.mean(axis=(1,2))
    d1=np.diff(y)
    d2=np.abs(np.diff(d1))
    coh=np.abs(np.median(np.diff(arr.astype('float32'),axis=0),axis=(1,2)))
    return {k:round(float(v),4) for k,v in dict(p95=np.percentile(abs(d1),95),std=np.std(d1),p95_med=np.percentile(abs(dy),95),p95_global=np.percentile(coh,95),hits=(abs(dy)>2.).sum(),coherent=(coh>=1.5).sum(),mean_jump=np.mean(np.abs(d1)),jerk=np.mean(d2),mean=y.mean()).items()}
def audit(key,label,force=False):
    dest=base/label
    dest.mkdir(parents=True,exist_ok=True)
    path=film(key)
    doc=dest/(key+'.json')
    if doc.exists() and not force:return
    offset=17.45 if key=='00' else 1.4
    seconds=5.0 if key!='sample' else 3.2
    a=band(path,offset,seconds)
    np.save(dest/(key+'.npy'),a)
    info=dict(key=key,file=path.name,stamp=path.stat().st_mtime_ns,offset=offset,seconds=seconds,metrics=stats(a))
    doc.write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    print(key,info['metrics'],flush=True)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('label')
    p.add_argument('keys',nargs='*')
    p.add_argument('--force',action='store_true')
    a=p.parse_args()
    for k in (a.keys or allunits()):audit(k,a.label,a.force)
