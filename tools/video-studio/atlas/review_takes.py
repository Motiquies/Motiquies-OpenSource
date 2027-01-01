"""Nonlinear camera on real, unaltered guest captures. All positions are relative to a movie.
Never apply this program to a live desktop. The bar at the bottom is outside the captured image.
"""
from pathlib import Path
from review_motion import *
from review_repair import REAL
import os

LEFT,TOP,RIGHT,BOTTOM=153,105,2557,1301
X,Y,L,HERE=68,154,1364,680

def gate_cam(prev,nxt,a,name):
    from repair_marks import AFTER
    left,top,right,bottom=(0,54,2560,1335) if name==AFTER else (LEFT,TOP,RIGHT,BOTTOM)
    k=glide((a-.01)/.72)
    x,y,w=(mix(v0,v1,k) for v0,v1 in zip(prev,nxt))
    w=min(w,right-left,(bottom-top)*L/HERE)
    h=w*HERE/L
    return (max(left,min(x-.5*w,right-w)),max(top,min(y-.5*h,bottom-h)),w,h)

def lens(c,pl,b,old,a,src):
    from repair_canvas import adjust
    from repair_marks import highlight,AFTER
    name=b.clip or pl.i.retake
    area=gate_cam(old,b.focus,a,name)
    f=pl.vid(Path(os.environ.get('TAKES','takes')).resolve()/(name+'.mp4'))
    assert (f.n/30)>src and f.fps==30
    frame=int(src*30+.00001)
    # Two isolated repaint frames in the 360 dialog lose the button text.
    # Hold the preceding real frame for those 33 ms. No click or dialog is dropped.
    if name=='repair-02-apps' and frame in (6497,6509):frame-=1
    im=f(frame)
    assert im.width()==2560 and im.height()==(1460 if name==AFTER else 1334)
    paper(c,X-10,Y-10,L+20,HERE+20,1,white,25)
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(X,Y,L,HERE),16,16),True)
    pic(c,im,X,Y,L,HERE,src=area)
    c.save()
    c.translate(X,Y);c.scale(L/area[2],HERE/area[3]);c.translate(-area[0],-area[1])
    adjust(c,name,frame,'clean')
    c.restore()
    highlight(c,name,src,area,(X,Y,L,HERE))
    c.save()
    c.translate(X,Y);c.scale(L/area[2],HERE/area[3]);c.translate(-area[0],-area[1])
    adjust(c,name,frame,'pointer',src*30)
    c.restore()
    c.restore()

def timing(i,fr):
    j,a,d=where(i,fr)
    b=i.steps[j]
    start=b.cut_in if b.cut_in>=0 else i.steps[j-1].stop if j else i.source_in
    src=start+(b.stop-start)*(fr-i.local[j])/i.durs[j]
    before=i.steps[j-1].focus if j else WIDE_START.get(i.index,(1354,704,2400))
    if b.cut_in>=0:before=(1217,655,2440)
    return j,a,d,b,start,src,before

def aside(c,i,j,b,age,d,t,speed):
    warn=any(w in b.cue for w in ['之前','保护','系统确认','仍有任务','核对后','次确认','挽留','保护资料'])
    col=WARM if warn else JADE
    first=arrive(t,.035,.55)
    q=arrive(age,.03,.43)
    layer(c,1660,488,first,26)
    paper(c,-191,-344,382,700,first,white,29)
    from repair_marks import visible
    f0=b.cut_in if b.cut_in>=0 else i.steps[j-1].stop if j else i.source_in
    hit=visible(b.clip or i.retake,f0+age*speed)
    badge,title={29:('通用入口','按全名找'),31:('例一 · 360 压缩','分清重装'),32:('例二 · 好压','读完按钮'),35:('例三 · 浏览器','保留资料')}.get(i.index,('Windows 10','操作实录'))
    label(c,badge,0,-285,307,OCEAN,first,30)
    write(c,title,0,-192,52,DEEP,'Bold',333,first,'c')
    if hit:
        amp,_,title=hit
        ischeck=title.startswith('*')
        col=0xffb95719 if ischeck else 0xff007d7b
        mark_alpha=first*amp
        box(c,-104,-131,34,23,5,None,alpha(col,mark_alpha),4)
        write(c,'先核对' if ischeck else '看这里',24,-108,29,col,'Bold',151,mark_alpha,'c')
    progress(c,-144,-150,288,(j+blend(age,0,d))/len(i.steps),JADE,first,9)
    layer(c,0,0,q,26)
    write(c,b.cue,0,-45,36,col,'Bold',335,q,'c')
    write(c,b.action,0,19,46,DEEP,'Bold',337,q,'c')
    line(c,(-35,65),(35,65),alpha(col,q),6,q)
    write(c,b.note,0,136,34,col,'Medium',339,q,'c')
    end(c)
    mode=('慢放' if speed<.995 else ('加速' if speed>1.005 else '实速'))
    label(c,mode+'  '+str(round(speed,2)).rstrip('0').rstrip('.')+'×',0,265,277,PLUM if speed>1.17 else JADE,q,31)
    end(c)

def show_take(pl,c,fr):
    i=pl.i
    if getattr(i,'retake','') not in ('repair-01-first','repair-02-apps'):
        raise ValueError('No approved extra desktop take for this lesson')
    j,a,d,b,start,src,before=timing(i,fr)
    t=fr/60
    if b.clip:
        mat.bed(c,i.ch,t)
        mat.head(c,i,'重启后复查 · 用系统解压同一份 ZIP','','','操作示例',t)
    else:slide_title(c,i,t,'操作示例')
    lens(c,pl,b,before,a,src)
    aside(c,i,j,b,a,d,t,(b.stop-start)/d)
WIDE_START={31:REAL[29][-1][-1].focus,32:REAL[31][-1][-1].focus,35:REAL[32][-1][-1].focus}
