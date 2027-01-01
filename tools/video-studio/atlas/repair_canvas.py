"""Per-frame lossless overlay for a reviewed screen take, with no desktop dependencies."""
from pathlib import Path
import os,sqlite3,skia as sk
from functools import lru_cache
from contextlib import closing
def root():
    return Path(os.environ.get('RET','proof'))/'pointers'
@lru_cache(3)
def db(name):
    f=root()/(name+'.sqlite')
    if not f.is_file():raise FileNotFoundError(f'Run repair_track, repair_large and repair_plate on the matching original recording: {name}')
    return sqlite3.connect(f.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
@lru_cache(180)
def layers(name,frame):
    rows=tuple(db(name).execute('select x,y,b from plate where f=? order by n',(frame,)))
    # Opening the desktop shortcut menu leaves a clipped 12 px triangle of the
    # previous native pointer on its upper left corner, too short for a stem match.
    # Recover just that undecorated fragment from the intact adjoining border.
    if name=='repair-03-after' and 11308<=frame<=11345:
        return rows[:-1]+((107,105,corner()),)+rows[-1:]
    return rows
@lru_cache(1)
def corner():
    import cv2
    from repair_plate import read_crop
    part=read_crop('repair-03-after',377.5,107,105,48,20)
    # Menu top and left edge are straight. Preserve the genuine border on each side.
    q=part[:,:15].copy()
    q[:,:]=part[:,25:40]
    q[:,:2]=part[14:15,:2]
    return cv2.imencode('.png',q)[1].tobytes()
@lru_cache(256)
def sprite(src):
    return sk.Image.MakeFromEncoded(sk.Data.MakeWithCopy(src))
def adjust(c,name,frame,part='all',clock=None):
    patches=layers(name,frame)
    has_pointer=(len(patches)>1 and not(name=='repair-02-apps' and frame>=513*30))
    # The button ring is on the desktop. Keep the tip and the entire cursor
    # above it and blend its antialiased edges only once.
    if part=='clean': patches=patches[:-1] if has_pointer else patches
    if part=='pointer':patches=patches[-1:] if has_pointer else ()
    for x,y,src in patches:
        img=sprite(src)
        if part=='pointer' and clock is not None:
            from pointer_path import place
            x,y=place(name,frame,clock,x,y,img.width(),img.height())
        c.drawImage(img,x,y,sk.SamplingOptions(sk.FilterMode.kLinear))
def reference(b,name,frame):
    import numpy as np,cv2
    for x,y,data in layers(name,frame):
        p=cv2.imdecode(np.frombuffer(data,dtype=np.uint8),cv2.IMREAD_UNCHANGED)
        h,w=p.shape[:2]
        if y<0:p=p[-y:];y=0
        if x<0:p=p[:,-x:];x=0
        t=b[y:y+h,x:x+w]
        p=p[:len(t),:t.shape[1]]
        a=p[:,:,3,None].astype(float)/255.
        t[:]=np.uint8(t*(1-a)+a*p[:,:,:3])
    return b
