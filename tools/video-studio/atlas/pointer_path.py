"""Resample ONLY the moving pointer of the recorded guest, never the app or clicks.

Capture repeats often hold a moving arrow for 2-5 frames. The scene and form text
remain untouched. Retain every stop and direction reversal. Never draw over
a frame which lacks a clean background plate for its original cursor.
"""
from functools import lru_cache
from bisect import bisect_right
from math import hypot, sqrt
import struct

SIZES={(18,28):(1,1),(26,36):(10,1),(27,36):(10,1),(19,30):(1,1),(24,24):(12,12)}
def _velocity(a,b,h,k):
    # Monotone cubic derivatives, in pixels per recorded frame.
    if a*b<=0:return 0.
    return 3*(h+k)/((2*k+h)/a+(k+2*h)/b)

def _knots(raw):
    groups=[]
    for tick,x,y,style in raw:
        if not groups or (x,y,style)!=groups[-1][1:]:
            groups.append((tick,x,y,style))
    if not groups:return []
    # Keep the start and end of every genuine stop. A position reached at
    # a shape change is also a hard constraint, e.g. arrow to pointing hand.
    points=[groups[0][:3]]
    anchor=0
    for n in range(1,len(groups)):
        tick,x,y,kind=groups[n]
        if (n<len(groups)-1 and groups[n+1][0]-tick<=3 and
                groups[n+1][3]==kind==groups[n-1][3] and
                tick-groups[anchor][0]<12 and kind!=(24,24)):continue
        path=groups[anchor:n+1]
        rawgap=path[1][0]-path[0][0]
        d=[hypot(e[1]-f[1],e[2]-f[2]) for e,f in zip(path,path[1:])]
        # Redistribute only motion, not resting/pressed frames. The first
        # repeated frame of each stop and the actual endpoint stay fixed.
        dist=sum(d)
        if path[0][3]!=kind:
            length=min(2.,rawgap)
        else:
            length=min(rawgap,max(1.15,min(5.8,dist/76.+.25)))
        begin=path[1][0]-length
        if begin>points[-1][0]+.01:
            points.append((begin,*path[0][1:3]))
        else:begin=points[-1][0]
        spacing=[max(.5,v)**.8 for v in d]
        total=sum(spacing)
        passed=0.
        for j in range(1,len(path)-1):
            passed+=spacing[j-1]
            t=begin+(tick-begin)*passed/total
            t=.23*path[j][0]+.77*t
            points.append((t,*path[j][1:3]))
        points.append((tick,x,y))
        anchor=n
    return points

def _shape(data):
    xs=[t for t,x,y in data]
    vals=[]
    for axis in (1,2):
        part=[row[axis] for row in data]
        widths=[b-a for a,b in zip(xs,xs[1:])]
        slope=[(b-a)/h for a,b,h in zip(part,part[1:],widths)]
        vel=[0.]+[_velocity(a,b,h,k) for a,b,h,k in zip(slope,slope[1:],widths,widths[1:])]+[0.]
        vals.append((part,vel))
    return xs,vals

@lru_cache(4)
def track(name):
    from repair_canvas import db
    con=db(name)
    records=[]
    # Cursor is stored as the last entry. Read only the PNG header.
    for t,m,x,y,blob in con.execute("SELECT f,max(n),x,y,substr(b,17,8) FROM plate GROUP BY f ORDER BY f"):
        size=struct.unpack('>II',blob)
        if not m or size not in SIZES or (name=='repair-02-apps' and t>=513*30):continue
        ax,ay=SIZES[size]
        records.append((t,x+ax,y+ay,size))
    blocks=[]
    for row in records:
        if not blocks or blocks[-1][-1][0]!=row[0]-1:blocks.append([])
        blocks[-1].append(row)
    out={}
    for b in blocks:
        spline=_shape(_knots(b))
        for tick,x,y,size in b:out[tick]=spline
    return out

def pos(track,t):
    xs,coords=track
    i=bisect_right(xs,t)-1
    if i<0 or i+1>=len(xs):return tuple(values[max(0,i)] for values,_ in coords)
    h=xs[i+1]-xs[i];u=max(0,min(1,(t-xs[i])/h))
    A=u*u*(3-2*u);B=h*u*(1-u)
    return tuple(seq[i]+A*(seq[i+1]-seq[i])+B*((1-u)*vel[i]-u*vel[i+1]) for seq,vel in coords)

def place(name,frame,clock,x,y,w,h):
    spline=track(name).get(frame)
    if spline is None or (w,h) not in SIZES or (w,h)==(24,24):return x,y
    x0,y0=SIZES[w,h]
    a,b=pos(spline,clock)
    return a-x0,b-y0
