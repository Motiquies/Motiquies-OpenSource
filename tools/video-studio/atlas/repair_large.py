"""Detect the 24-by-38 Workstation Player recording cursor (different from Workstation)."""
from repair_track import *
@lru_cache(None)
def big():
    c=cv2.VideoCapture(str(TAKES/'repair-03-after.mp4'))
    c.set(1,384*30);_,b=c.read();c.release()
    ref=cv2.cvtColor(b[945:983,1456:1480],cv2.COLOR_BGR2GRAY)
    return np.where(ref<133)
def large(b):
    z=cv2.threshold(b,101,255,cv2.THRESH_BINARY_INV)[1]
    z=cv2.erode(z,np.ones((30,1),np.uint8),anchor=(0,0))
    aa=cv2.bitwise_and(z[:-38,:-24],cv2.compare(b[14:-24,5:-19],185,cv2.CMP_GT))
    q=cv2.findNonZero(aa)
    if q is None:return []
    x,y=q.reshape(-1,2).T
    by,bx=big()
    pix=b[y[:,None]+by,x[:,None]+bx]
    levels=np.asarray([(b[y+dy,x+dx]>185) for dx,dy in [(3,19),(4,9),(8,14),(15,20),(18,22),(7,23),(3,26),(11,21)]])
    s=(pix<158).mean(axis=1)
    return [[int(x[i]),int(y[i]),round(float(s[i]),3),0] for i in np.where((levels.sum(axis=0)>=7)&(s>.87))[0]]
def add(name):
    d=raw(name)
    cap=cv2.VideoCapture(str(TAKES/(name+'.mp4')))
    out={}
    for ini,end in RANGES[name]:
        cap.set(1,ini*30)
        for f in range(ini*30,end*30):
            if name!='repair-03-after' and any(q>.95 for r in d[f] for x,y,q,v in r):cap.grab();continue
            yes,b=cap.read();assert yes
            q=cv2.cvtColor(b[:1291],cv2.COLOR_BGR2GRAY)
            lst=large(q)
            if lst:out[f]=lst
    cap.release()
    (WORK/(name+'-large.json')).write_text(json.dumps(out))
    print(name,len(out),list(out.items())[::max(1,len(out)//6)],flush=True)
if __name__=='__main__':
    for n in reversed(RANGES):add(n)
