"""Correct the double raster in archived screen recordings, in source pixels before zoom.

The operating system painted the window's own arrow 11 px right and 45 px down.
Workstation's small guest arrow is sometimes still visible from the previous pause.
The camera track comes from the recording, never from target rectangles. At rest, keep
the guest arrow. During motion restore only the cursor silhouette from the nearest
matching unoccupied frame, then re-register the recorded shape. No generated clicks.
"""
from repair_track import *
from collections import defaultdict, Counter
from itertools import groupby
import sqlite3, math, zlib
H,N,T,B,BLOCK=range(5)
SIZES=[(18,28),(12,19),(26,36),(24,38),(24,24)]
PAD=5
DATES={k:tuple((a*30,b*30) for a,b in r) for k,r in RANGES.items()}
def packets(name):
    tr=raw(name)
    larger=json.loads((WORK/(name+'-large.json')).read_bytes())
    d={i:[(x,y,k) for k,r in enumerate(rows+[larger.get(str(i),[])]) for x,y,q,v in r if q>.94] for i,rows in tr.items()}
    if name=='repair-02-apps':
        v=cv2.VideoCapture(str(TAKES/(name+'.mp4')));v.set(1,244*30)
        for i in range(244*30,254*30):
            ok,b=v.read()
            z=b[769:980,857:1240].astype('int16')
            y,x=np.where((z[:,:,2]-z[:,:,0]>92)&(z[:,:,1]<125))
            if 70<len(x)<395 and x.max()-x.min()==23 and y.max()-y.min()==23:
                assert not any(k!=N for _,_,k in d[i]),d[i]
                d[i].append((int(x.min())+857,int(y.min())+769,BLOCK))
        v.release()
    return d
def read_crop(n,t,x,y,w,h):
    v=cv2.VideoCapture(str(TAKES/(n+'.mp4')))
    v.set(1,round(t*30));ok,b=v.read();v.release();assert ok
    return b[y:y+h,x:x+w].copy()
@lru_cache(None)
def brush(k):
    # Separate the actual white fill and dark outline by comparing two real backgrounds.
    if k==BLOCK:
        w=read_crop('repair-02-apps',247.2,1003,896,24,24)
        a=w.astype('int16')
        mask=np.uint8(np.clip(((a[:,:,2]-a[:,:,0]).astype(float)-9)*1.75,0,255))
        return np.dstack([w,mask])
    if k==H:
        w=read_crop('repair-02-apps',213.6,1167,865,18,28)
        d=read_crop('repair-02-apps',283,1105,638,18,28)
    elif k==B:
        w=read_crop('repair-03-after',384,1456,945,24,38)
        d=read_crop('repair-03-after',375.3,169,224,24,38)
    elif k==T:
        w=read_crop('repair-02-apps',368.9,1650,901,26,36)
        # The recorded hand is consistently against a light background. Retain its contour.
        a=cv2.cvtColor(w,cv2.COLOR_BGR2GRAY)
        edge=np.uint8(a<162)
        edge[:2,:8]=0
        edge=cv2.morphologyEx(edge,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
        edge=cv2.dilate(edge,np.ones((3,3),np.uint8))
        cts,_=cv2.findContours(edge,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        body=cv2.drawContours(np.zeros_like(a),cts,-1,255,-1)
        # Preserve the open gaps between fingers.
        body[:8,:8]=0
        body[:8,14:]=0
        body[:18,:7]=0
        alpha=np.minimum(body,np.clip(255-(a.astype(float)-90)*1.2,0,255)).astype(np.uint8)
        fill=np.zeros_like(body)
        cv2.fillPoly(fill,[np.array([(10,3),(11,3),(11,10),(22,12),(24,15),(23,27),(18,32),(13,33),(5,25),(3,21),(10,21)])],255)
        alpha=np.maximum(alpha,fill)
        return np.dstack([w,alpha])
    elif k==N:
        n=patterns()[1]
        mask=cv2.fillPoly(np.uint8(n<162),[np.array([(0,0),(11,11),(7,12),(8,17),(7,18),(4,13),(0,16)])],1)
        return np.dstack([n,n,n,np.uint8(mask*255)])
    # Compressed colour sub-sampling introduces false blue edges. Isolate luma.
    w=cv2.cvtColor(w,cv2.COLOR_BGR2GRAY).astype(float)
    d=cv2.cvtColor(d,cv2.COLOR_BGR2GRAY).astype(float)
    wb=np.median(w[:4,-4:]);db=np.median(d[:4,-4:])
    a=np.clip(1-(w-d)/(wb-db),0,1)
    a[a<.12]=0;a[a>.89]=1
    ink=np.uint8(np.clip((w-wb*(1-a))/np.maximum(.01,a),0,255))
    return np.dstack([ink,ink,ink,np.uint8(a*255)])
def rect(key):
    x,y,k=key
    w,h=SIZES[k]
    return max(0,x-PAD),max(0,y-PAD-(12 if k in (N,H) else 0)), min(x+w+PAD+(14 if k in (N,H) else 0),2560),y+h+PAD
def overlaps(roi,other):
    a,b,r,t=roi
    x,y,k=other
    w,h=SIZES[k]
    return (x-2<r and y-3<t and x+w+2>a and y+h+2>b)
def targets(entries):
    active=[v for v in entries if v[-1]!=N]
    assert len(active)<=1,active
    if not active:return []
    return active+[k for k in entries if k[-1]==N]
def instances(d):
    g=defaultdict(list)
    for f,lst in d.items():
        for key in targets(lst):
            g[key].append(f)
    return g
def source_frames(name):
    c=cv2.VideoCapture(str(TAKES/(name+'.mp4')))
    for left,right in DATES[name]:
        c.set(1,left)
        for i in range(left,right):
            ok,b=c.read();assert ok
            yield i,b
    c.release()
def bank(name,d):
    wanted=defaultdict(list)
    for key,fs in instances(d).items():
        roi=rect(key)
        a,b=fs[0],fs[-1]
        # Look forward as well as back. Never copy a second cursor over the first.
        for k in (1,3,7,12,22,36,60,92,125,170,225,360,525,720,980):
            for t in (a-k,b+k):
                if t in d and not any(overlaps(roi,e) for e in d[t]):wanted[t].append(key)
    choices=defaultdict(list)
    for i,b in source_frames(name):
        for key in wanted.get(i,()):
            x,y,r,s=rect(key)
            choices[key].append((i,b[y:s,x:r].copy()))
    return choices
def focusmask(key,v):
    u,l,r,s=rect(key);gx,gy,k=key
    x,y=gx-u,gy-l
    h,w=v.shape[:2]
    m=np.zeros((h,w),'uint8')
    a=brush(k)[:,:,3]
    hh=min(len(a),h-y);ww=min(a.shape[1],w-x)
    m[y:y+hh,x:x+ww]=a[:hh,:ww]
    # A busy arrow occasionally includes a small blue ring above its tip.
    if k==H:
        if y>=10:
            patch=v[y-10:y+11,x+10:x+32].astype('int16')
            blue=(patch[:,:,0]-patch[:,:,2]>65)&(patch[:,:,0]>136)
            if np.count_nonzero(blue)>42 and np.count_nonzero(blue)<355:
                yy,xx=np.mgrid[:blue.shape[0],:blue.shape[1]]
                radius=(xx-11)**2+(yy-11)**2
                if (blue & (radius>=39) & (radius<144)).sum()>48 and blue[radius<27].mean()<.65:
                    cv2.circle(m,(x+21,y+1),12,255,-1)
    if k==N and y>=10:
        sample=v[y-9:y+10,x+5:x+25].astype('int16')
        blue=(sample[:,:,0]-sample[:,:,2]>65)&(sample[:,:,0]>136)
        if 28<blue.sum()<248:
            yy,xx=np.mgrid[:blue.shape[0],:blue.shape[1]]
            rad=(xx-9)**2+(yy-9)**2
            if (blue & (rad>8) & (rad<82)).sum()>35 and blue[rad<9].mean()<.62:
                cv2.circle(m,(x+14,y),9,255,-1)
    return cv2.dilate(np.uint8(m>15),np.ones((5,5),np.uint8))*255
def restore(f,key,v,others):
    m=focusmask(key,v)
    outside=(m==0)
    patches=others.get(key,())
    best=math.inf
    out=None
    collar=cv2.dilate(m,np.ones((7,7),np.uint8))>m
    outweights=outside.astype('uint8')
    border=collar.astype('uint8')
    divisor=max(1,3*np.count_nonzero(outside))
    div2=max(1,3*np.count_nonzero(collar))
    for t,img in patches:
        coarse=cv2.norm(v,img,cv2.NORM_L1,outweights)/divisor
        if coarse*.5>best:continue
        score=.5*coarse+.5*cv2.norm(v,img,cv2.NORM_L1,border)/div2+min(.85,abs(f-t)*.004)
        if score<best:best,out=score,img
    if best>1.45:
        # No neighbouring plate during a moving background. Restrict to the cursor pixels.
        out=cv2.inpaint(v,m,3,cv2.INPAINT_TELEA)
        # Restore single-pixel rules or smooth solids directly from two unoccluded endpoints.
        for row in np.flatnonzero(m.any(axis=1)):
            idx=np.flatnonzero(m[row])
            left,right=idx[0]-1,idx[-1]+1
            if left<2 or right+2>=m.shape[1]:continue
            q=np.vstack([v[row,left-2:left+1],v[row,right:right+3]])
            if np.ptp(q,axis=0).max()<10:out[row,idx]=np.median(q,axis=0)
    return np.dstack([out,m]),min(999,best)
def layer(row,x,y,p):
    ok,a=cv2.imencode('.png',p,[cv2.IMWRITE_PNG_COMPRESSION,1]);assert ok
    row.append((x,y,a.tobytes()))
def layers(f,b,d,others,name='repair-02-apps'):
    entries=targets(d[f])
    output=[];err=[]
    for key in entries:
        x,y,r,s=rect(key)
        restorepatch,best=restore(f,key,b[y:s,x:r],others)
        layer(output,x,y,restorepatch)
        err.append(round(best,1))
    if entries:
        x,y,k=entries[0]
        g=brush(k)
        if k==B:
            g=cv2.resize(g,(19,30),interpolation=cv2.INTER_AREA)
        # Arrow hotspot inside the recorded 18 px sprite, pointing hand tip inset 10 px.
        # For the hand at (1650,901) this puts the index finger at (1644,856).
        if name!='repair-02-apps' or f/30<513:
            layer(output,x-(16 if k==T else 11),y-45,g)
    return output,err
def process(name):
    d=packets(name)
    counts=Counter(len(targets(v)) for v in d.values())
    print(name,len(d),counts,len(instances(d)),flush=True)
    others=bank(name,d)
    fout=WORK/(name+'.sqlite')
    tmp=fout.with_suffix('.work')
    if tmp.exists():tmp.unlink()
    con=sqlite3.connect(tmp)
    con.execute('CREATE TABLE plate(f INTEGER, n INTEGER, x INTEGER, y INTEGER, b BLOB, PRIMARY KEY (f,n)) WITHOUT ROWID')
    metrics={}
    for f,b in source_frames(name):
        output,err=layers(f,b,d,others,name)
        if output:
            metrics[f]=err
            con.executemany('INSERT INTO plate VALUES (?,?,?,?,?)',((f,j,*p) for j,p in enumerate(output)))
    con.commit();con.close()
    tmp.replace(fout)
    (WORK/(name+'-quality.json')).write_text(json.dumps(metrics))
    print('done',name,len(metrics),sum(any(v>5.1 for v in e) for e in metrics.values()),flush=True)
if __name__=='__main__':
    for name in list(sys.argv[1:]) or list(RANGES):process(name)
