"""Offline coordinate registration of the window recording, in its own pixel scale.
The native GPU cursor switches from 18 x 28 to a 27 x 36 hand on hyperlinks.
This is not the nearest-neighbour cursor from the older all-apps lesson.
"""
from pointer_evidence import *
NAME='repair-04-provider'
RANGES[NAME]=[(81,104),(254,266),(280,321),(374,410),(526,556),(627,646)]
import repair_plate as plate
from repair_plate import read_crop, H, N, T

def frame(f,x,y,w,h):
    return read_crop(NAME,f/30,x,y,w,h)
def grey(src):
    return cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)
@lru_cache(None)
def art(k):
    if k==H:
        src=grey(frame(8852,973,787,18,28))
        rgba=cv2.cvtColor(src,cv2.COLOR_GRAY2BGRA)
        # Outline samples at white backdrop; fill from the same real contour.
        pts=[(0,0),(2,1),(17,16),(17,18),(11,18),(14,24),(14,26),(10,27),(7,21),(3,24),(0,24)]
        a=cv2.fillPoly(np.zeros_like(src),[np.int32(pts)],255)
        a[src<198]=255
        rgba[:,:,3]=a
    if k==T:
        b=frame(9148,1167,762,27,36)
        src=grey(b)
        rgba=cv2.cvtColor(src,cv2.COLOR_GRAY2BGRA)
        pts=[(0,18),(5,18),(7,20),(7,1),(10,0),(12,0),(12,7),(15,7),(16,9),(20,9),(21,10),(25,10),(26,12),(26,27),(22,32),(18,35),(12,35),(7,31),(1,24),(0,22)]
        a=cv2.fillPoly(np.zeros_like(src),[np.int32(pts)],255)
        rgba[:,:,3]=a
    return rgba
@lru_cache(None)
def template(k):
    raw=art(k); a=raw[:,:,3]>0
    dark=tuple(np.asarray(x,dtype=np.int32) for x in np.where(a&(raw[:,:,1]<99)))
    light=tuple(np.asarray(x,dtype=np.int32) for x in np.where(a&(raw[:,:,1]>228)))
    return dark,light
def detect(q):
    # A point is accepted only if both the full dark and the light silhouettes fit.
    h,w=q.shape
    m=cv2.threshold(q,103,255,cv2.THRESH_BINARY_INV)[1]
    m=cv2.erode(m,np.ones((20,1),np.uint8),anchor=(0,0))
    z=cv2.bitwise_and(m[:-16,:-3],cv2.compare(q[16:,3:],201,cv2.CMP_GT))
    pts=cv2.findNonZero(z)
    if pts is None:return None
    yy,xx=pts.reshape((-1,2))[:,::-1].T
    best=None
    for k,dx,dy in [(H,0,0),(T,7,1)]:
        x=xx-dx;y=yy-dy
        bh,bw=art(k).shape[:2]
        good=(x>=0)&(y>=0)&(x+bw<=w)&(y+bh<=h)
        x,y=x[good],y[good]
        if not len(x):continue
        (ay,ax),(by,bx)=template(k)
        # Narrow core rejects text and background dark bars independent of wallpaper.
        ii=np.where((q[y[:,None]+by[::9],x[:,None]+bx[::9]]>181).mean(1)>.78)[0]
        if not len(ii):continue
        x=x[ii];y=y[ii]
        ink=q[y[:,None]+ay,x[:,None]+ax]
        fill=q[y[:,None]+by,x[:,None]+bx]
        fit=np.minimum((ink<145).mean(1),(fill>177).mean(1))
        diff=fill.mean(1)-ink.mean(1)
        j=np.argmax(fit+diff/600)
        if fit[j]<.86 or diff[j]<151:continue
        rank=float(fit[j]+diff[j]/600)
        if not best or rank>best[0]:best=(rank,int(x[j]),int(y[j]),k)
    return best
def scan():
    d={};old=None;prev=None
    for f,b in plate.source_frames(NAME):
        a=grey(b)
        if prev is None or cv2.norm(a,prev,cv2.NORM_INF)>0:old=detect(a)
        prev=a
        d[f]=[] if not old else [old[1:]]
        if f%360==0:print(f,old,flush=True)
    (WORK/(NAME+'-scaled.json')).write_text(json.dumps(d),encoding='utf8')
    return d
def report(d):
    print('frames',len(d),sum(bool(v) for v in d.values()))
    cue=Path(os.environ['RET'])/'return-review/security/cut/cues.json'
    for e in json.loads(cue.read_bytes())['events']:
        if not e['click_window_s']:continue
        fr=round(e['click_window_s'][0]*30)
        x,y,w,h=e['rect_xywh']
        near=[]
        for i in range(fr-5,fr+3):
            for a,b,k in d.get(i,[]):
                px=a+(10-16 if k==T else -10)-x;py=b-44-y
                near.append((px,py,int(bool(0<=px<w and 0<=py<h))))
        print(e['id'],w,h,near[-2:],sum(i[-1] for i in near))
def setup():
    plate.SIZES[T]=(27,36)
    old=plate.brush
    plate.brush=lambda k: art(k) if k in (H,T) else old(k)
    plate.DATES[NAME]=[(a*30,b*30) for a,b in RANGES[NAME]]
def edge_points():
    main=WORK/(NAME+'.sqlite')
    d=__import__('json').loads((WORK/(NAME+'-scaled.json')).read_bytes())
    z={};occupied={}
    ranges=[(2460,2524),(8442,8506),(11716,11764),(11774,11801),(15802,15890)]
    a=art(0)[:,:,0]
    by,bx=template(0)[1]
    v=cv2.VideoCapture(str(TAKES/(NAME+'.mp4')))
    for l,r in ranges:
        v.set(1,max(l-90,0))
        for f in range(max(0,l-90),r+90):
            _,b=v.read()
            occupied[f]=b[-150:,:340].copy()
            if f<l or f>=r or d[str(f)]:continue
            p=grey(b[-56:,:290])
            match=[]
            for y in range(28,49):
                x=np.where(p[y,:266]<76)[0]
                if not len(x):continue
                ay,ax=np.where(a[:56-y]<129)
                h=by<56-y
                score=np.minimum((p[y+ay,x[:,None]+ax]<141).mean(1),(p[y+by[h],x[:,None]+bx[h]]>174).mean(1))
                i=int(np.argmax(score))
                if score[i]>.94:match.append((score[i],int(x[i]),y+1278))
            if match:
                m=max(match);z[f]=[((m[1],m[2],0),b[-100:,:320].copy())]
    v.release()
    print('clipped arrows',len(z),flush=True)
    # Restrict replacement pixels strictly to this fragment, the transparent cursor and its pad.
    import sqlite3
    ctx=sqlite3.connect(main)
    with ctx:
        for f,[(key,strip)] in z.items():
            kx,ky,k=key; patch=[]
            x,y,r,s=plate.rect(key)
            region=strip[y-1234:s-1234,x:r]
            mask=plate.focusmask(key,region)
            near=[ix for ix in (f-1,f-4,f+11,f-14,f+35,f-35,f+55,f-55,f+90,f-90) if str(ix) in d and ix not in z and all(not plate.overlaps((x,y,r,s),pt) for pt in d[str(ix)])]
            candidates={key:[(alt,occupied[alt][y-1184:s-1184,x:r]) for alt in near[:3]]}
            take,err=plate.restore(f,key,region,candidates)
            plate.layer(patch,x,y,take)
            plate.layer(patch,kx-11,ky-45,art(H))
            ctx.executemany("INSERT OR REPLACE INTO plate VALUES (?,?,?,?,?)",[(f,ix,*ob) for ix,ob in enumerate(patch)])
    ctx.close()
if __name__=='__main__':
    setup()
    file=WORK/(NAME+'-scaled.json')
    d={int(i):[tuple(a) for a in v] for i,v in json.loads(file.read_bytes()).items()} if file.exists() else scan()
    report(d)
    if '--build' in sys.argv:
        plate.packets=lambda n:d
        plate.process(NAME)
    if '--edge' in sys.argv or '--build' in sys.argv:edge_points()
