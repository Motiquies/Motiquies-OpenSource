"""Locate the two cursor rasters in captured movies only. No OS or live input access.
The small, native cursor belongs to the guest. The large repeated-pixel arrow was encoded by
the outer window recorder, whose capture DPI differs from VMware's display DPI.
"""
import quiet,cv2,numpy as np,os,json,sys,time
from pathlib import Path
from functools import lru_cache
cv2.setNumThreads(1)
TAKES=Path(os.environ.get('TAKES','takes'))
WORK=Path(os.environ.get('RET','proof'))/'pointers'
RANGES={'repair-01-first':[(366,383)],'repair-02-apps':[(198,398),(490,551)],'repair-03-after':[(368,397)]}
@lru_cache(maxsize=1)
def refs():
    v=cv2.VideoCapture(str(TAKES/'repair-02-apps.mp4'))
    def one(t,x,y,w,h):
        v.set(1,round(t*30));ok,b=v.read();assert ok
        return cv2.cvtColor(b[y:y+h,x:x+w],cv2.COLOR_BGR2GRAY)
    host=one(213.6,1167,865,18,28)
    native=one(210.2,1255,815,12,19)
    v.release()
    return host,native
def match(b,ref,native=False):
    # Thin upright stem, bright centre. Locate only the tip of each pointer, not any text.
    h,w=ref.shape
    dark=cv2.threshold(b,105 if native else 85,255,cv2.THRESH_BINARY_INV)[1]
    height=15 if native else 22
    stem=cv2.erode(dark,np.ones((height,1 if native else 2),'uint8'),anchor=(0,0))
    z=stem[:-h,:-w]
    base=b[8:-h+8,3:-w+3]
    msk=cv2.bitwise_and(z,cv2.compare(base,182,cv2.CMP_GT))
    if not native:
        msk=cv2.bitwise_and(msk,cv2.compare(b[3:-h+3,1:-w+1],94,cv2.CMP_LT))
    a=cv2.findNonZero(msk)
    if a is None:return []
    x,y=a.reshape(-1,2).T
    fg=np.where(ref<150)
    # Select against the darkest shape, not against the whole white background.
    pix=b[y[:,None]+fg[0][None,:],x[:,None]+fg[1][None,:]]
    structural=(pix<166).mean(axis=1)
    out=[]
    for idx in np.flatnonzero(structural>.75):
        rx,ry=int(x[idx]),int(y[idx])
        part=b[ry:ry+h,rx:rx+w]
        score=np.mean(cv2.absdiff(part,ref)[fg])
        quality=float(structural[idx]-.30*score/180.)
        if quality>.66:out.append((rx,ry,round(quality,3)))
    out.sort(key=lambda p:-p[2])
    return out[:4]
def scan(name,ts=1):
    WORK.mkdir(exist_ok=True,parents=True)
    q=WORK/(name+('-all' if ts==1 else '-step'+str(ts))+'.json')
    h,n=refs()
    cap=cv2.VideoCapture(str(TAKES/(name+'.mp4')))
    assert abs(cap.get(5)-30)<.1
    results={}
    for t,end in RANGES[name]:
        cap.set(1,t*30);prev=None;lst=None
        for f in range(t*30,end*30):
            if f%ts:cap.grab();continue
            ok,z=cap.read();assert ok
            b=cv2.cvtColor(z,cv2.COLOR_BGR2GRAY)
            if prev is not None and cv2.norm(b,prev,cv2.NORM_INF)==0.:r=lst
            else:r=[match(b,h),match(b,n,True)]
            results[f]=r;prev=b;lst=r
            if not f%900:print(name,f//30,flush=True)
    cap.release()
    q.write_text(json.dumps(results,separators=(',',':')))
    print(name,len(results),sum(1 for a,b in results.values() if a),sum(1 for a,b in results.values() if b),flush=True)
if __name__=='__main__':
    for name in RANGES:scan(name,int(sys.argv[1]) if len(sys.argv)>1 else 1)
