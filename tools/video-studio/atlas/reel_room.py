"""Local master clips supplied by the server owner. Do not redistribute the footage with source."""
from pathlib import Path
import os,csv,hashlib
from functools import lru_cache
@lru_cache(100)
def footage(label):
    """Use neutral aliases from the verified private gallery."""
    import json, re
    label=str(label)
    if not re.fullmatch(r"[a-zA-Z0-9_-]+",label):
        raise ValueError("Invalid rush identifier")
    root=Path(os.environ['MQ_GUIDE_RUSHES'])
    record=json.loads((root/'index.json').read_text('utf8'))[label]
    path=root/record['name']
    if path.parent!=root or not path.is_file() or path.is_symlink():
        raise FileNotFoundError(label)
    with path.open('rb') as src:
        if hashlib.file_digest(src,'sha256').hexdigest()!=record['sha256']:
            raise ValueError("Rush checksum failed for "+label)
    return str(path)


from pen import *
from shore import native
import numpy as np, cv2
# Each path uses a real segment of the owner's archive. No audio is read.
VIEWS={
  '00':'0-sea-mid','01':'street-wide','01A':'jinkela-lane','01B':'factory-wide','01C':'south-copper',
  '02':'shore-green','02B':'factory-near','03':'pink-lane','04':'1980-north-high',
  '06':'bay-river','07':'1120-sea-walk','08':'front-cafe','09':'factory-transmission',
  '10':'valley-heart','10A':'n1740-au-works','10B':'shore-garden','10C':'street-level',
  '11':'factory-slow-push','11A':'batch-copper-follow','11B':'trees-tracks',
  '12':'880-s-rise','12A':'two-canopy','12B':'560-v-ridge','12C':'0-sea-mid',
  '13':'shore-west','13A':'1860-au-cross'
}
class Reel:
    def __init__(self,label):
        self.cap=cv2.VideoCapture(footage(label),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
        assert self.cap.isOpened(),label
        self.count=round(self.cap.get(7)); self.fps=self.cap.get(5)
        self.frame=None;self.pos=-1
    def __del__(self):self.cap.release()
    def get(self,n):
        n=max(0,min(self.count-1,int(n)))
        if self.pos==n:return self.frame
        if self.pos>n or n-self.pos>60:
            self.cap.set(1,n);self.pos=n-1
        while self.pos+1<n:self.cap.grab();self.pos+=1
        ok,self.frame=self.cap.read();self.pos=n
        if not ok:raise RuntimeError(('master frame missing',n))
        return self.frame
@lru_cache(maxsize=5)
def reel(label):return Reel(label)
@lru_cache(maxsize=5)
def _small_frame(label,n):
    return cv2.resize(reel(label).get(n),(1224,689),interpolation=cv2.INTER_AREA)

@lru_cache(maxsize=5)
def widescreen(label,n):
    return native(cv2.cvtColor(_small_frame(label,n),cv2.COLOR_BGR2BGRA))

def dissolve(label,n):
    """Interpolate opaque frames first. Two source-over draws would pump the opacity."""
    q=reel(label)
    n=max(0.,min(n,q.count-1))
    u=int(n)
    f=n-u
    if f<=1e-7 or u>=q.count-1:return widescreen(label,u)
    if f>=1.-1e-7:return widescreen(label,u+1)
    a=_small_frame(label,u)
    b=_small_frame(label,u+1)
    rgb=cv2.addWeighted(a,1.-f,b,f,0.)
    return native(cv2.cvtColor(rgb,cv2.COLOR_BGR2BGRA))
def backdrop(c,t,dx=0,key='00'):
    label=VIEWS.get(key,'0-sea-mid')
    q=reel(label);rate=min(q.fps,(q.count-3)/12.8)
    n=(1-math.exp(-max(0.,t)*rate/(q.count-1)))*(q.count-1) if rate<q.fps else t*rate
    n=min(q.count-1,n)
    # The light part of the page carries the heading. Only the real coastline shows through below.
    lvl=gate(t,0,.68)
    if lvl<.001:return
    c.save()
    path=sk.Path().moveTo(-10,260).cubicTo(560,520,1200,38,1940,187).lineTo(1940,970).lineTo(-10,970).close()
    c.clipPath(path,True)
    z=2056+26*math.sin(t*.23)
    x=-(z-1920)*.5-max(-49,min(dx*.28,49));y=-147+12*math.sin(.21*t)
    pic(c,dissolve(label,n),x,y,z,z*9/16,.81*lvl)
    c.drawRect(R(0,0,W,H),grad(0,164,0,955,0xffedf9fb,0xc2e7f5f6,0xaee7f5f6,0x82d5f1f3,0xf9effafa,stops=[0,.24,.58,.84,1]))
    c.restore()
    stroke(c,path,alpha(white,.65*lvl),3.2)
@lru_cache(maxsize=180)
def cargo(fr):
    # Native animation from V44, panel 312. Remove only the flat panel colour from the little boat.
    bgr=reel('312').get(fr)[82:305,61:368]
    v=np.clip((210-bgr[:,:,2].astype('float32'))/43.,0.,1.)
    if v.max()<.1:raise ValueError(fr)
    z=np.concatenate((bgr*v[:,:,None],v[:,:,None]*255.),axis=2).astype('uint8')
    return native(cv2.resize(z,(120,87),interpolation=cv2.INTER_AREA))
def parcel(c,x,y,t,a=1.):
    fq=round((t*24.)%310)*2
    c.save()
    haze(c,x,y-13,69,40,white,.72*a)
    pic(c,cargo(fq),x-48,y-53,97,70,a)
    c.restore()
