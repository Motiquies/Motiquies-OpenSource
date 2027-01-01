"""Image-space track of the two cursor layers in the three recorded desktop clips.
Work only on previously captured 30p footage. No input or live desktop integration.
"""
from pointer_evidence import *
@lru_cache(None)
def patterns():
    c=cv2.VideoCapture(str(TAKES/'repair-02-apps.mp4'))
    c.set(1,11067);_,b=c.read();c.release()
    h,n=refs()
    hand=cv2.cvtColor(b[901:937,1650:1676],cv2.COLOR_BGR2GRAY)
    return h,n,hand
@lru_cache(None)
def masks(idx):
    v=patterns()[idx]
    if idx==0:
        light=[(3,6),(3,12),(9,13),(7,16),(14,16),(3,18),(6,10),(5,15)]
    if idx==1:
        light=[(2,4),(2,8),(5,8),(9,11),(5,11),(3,11),(1,13),(3,6)]
    if idx==2:
        light=[(10,6),(10,13),(14,12),(18,12),(22,14),(12,20),(15,27),(14,31)]
    y,x=np.where(v<112)
    return np.array(light).T, x,y
def scan0(b,arr,idx):
    if arr is None:return []
    ref=patterns()[idx]
    H,W=ref.shape
    x,y=arr.reshape(-1,2).T
    if idx==2:x,y=x-8,y-2
    m=(x>=0)&(y>=0)&(x+W<b.shape[1])&(y+H<b.shape[0])
    x,y=x[m],y[m]
    (lx,ly),bx,by=masks(idx)
    if not len(x):return []
    m=(b[y[:,None]+ly,x[:,None]+lx]>190).sum(axis=1)>=7
    x,y=x[m],y[m]
    if not len(x):return []
    vals=b[y[:,None]+by,x[:,None]+bx]
    fit=(vals<150).mean(axis=1)
    bright=b[y[:,None]+ly,x[:,None]+lx]
    a1=bright.mean(axis=1)-vals.mean(axis=1)
    order=np.argsort(-fit-a1/380.)
    result=[]
    for i in order:
        if fit[i]<.815 or a1[i]<139:continue
        if any(abs(int(x[i])-u)<4 and abs(int(y[i])-v)<4 for u,v,*_ in result):continue
        result.append([int(x[i]),int(y[i]),round(float(fit[i]),3),int(a1[i])])
    return result[:4]
def locate(b):
    m=cv2.threshold(b,111,255,cv2.THRESH_BINARY_INV)[1]
    # Cursor stems repeated over a high-contrast core; reject all-black areas before matching.
    ans=[]
    for idx,(h,w,dx,dy) in enumerate([(20,2,3,9),(15,1,2,7),(18,2,2,6)]):
        a=cv2.erode(m,np.ones((h,w),np.uint8),anchor=(0,0))
        rr=cv2.bitwise_and(a[:-dy,:-dx],cv2.compare(b[dy:,dx:],161,cv2.CMP_GT))
        ans.append(scan0(b,cv2.findNonZero(rr),idx))
    return ans
def scan(name):
    cap=cv2.VideoCapture(str(TAKES/(name+'.mp4')))
    store={}
    for ini,end in RANGES[name]:
        cap.set(1,ini*30)
        prev=None
        for no in range(ini*30,end*30):
            ok,b=cap.read();assert ok
            q=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
            if prev is None or cv2.norm(q,prev,cv2.NORM_INF)>0:
                r=locate(q)
            store[no]=r
            prev=q
            if not no%1200:print(name,no/30,flush=True)
    cap.release()
    WORK.mkdir(exist_ok=True,parents=True)
    (WORK/(name+'-track.json')).write_text(json.dumps(store,separators=(',',':')))
    print(name,len(store),[sum(bool(a[i]) for a in store.values()) for i in range(3)],flush=True)
def raw(name):
    return {int(i):x for i,x in json.loads((WORK/(name+'-track.json')).read_bytes()).items()}
if __name__=='__main__':
    for name in list(sys.argv[1:]) or list(RANGES):scan(name)
