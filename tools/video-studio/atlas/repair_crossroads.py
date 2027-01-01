"""01A. Compare actual clips to transfer a decision to an unfamiliar product.
All frames are extracts of raw recordings or previously timed footage.
No simulated Windows controls, no mouse overlay on the software gallery.
"""
from review_motion import *
from pathlib import Path
import os

# n refers to the timed source shot. 'live' uses the uncut 30p guest recording.
# These intervals are only used *after* the full, continuous demonstrations.
def frame(pl,n,t):
    r=Path(os.environ['RET'])
    if n=='live':
        p=r/'takes'/'repair-02-apps.mp4'
    elif n=='site':
        p=r/'acquire'/'raw'/'7zip.mp4'
    else:
        p=r/'card-film'/'01A'/('%02d.mp4'%n)
    v=pl.vid(p)
    return v(round(t*v.fps))

def section(c,img,src,cx,cy,w,q,highlight=None,h=0,tone=JADE):
    # Keep the annotation in source pixels when the optical scale changes.
    sx,sy,sw,sh=src
    sc=w/sw
    x=cx-w/2;y=cy-sh*sc/2
    box(c,x-2,y-2,w+4,sh*sc+4,3,alpha(mat.pair(tone,white,.74),q))
    pic(c,img,x,y,w,sh*sc,q,src=src)
    if h and highlight:
        l,u,r,k=highlight
        x+=(l-sx)*sc;y+=(u-sy)*sc
        w0=r*sc;h0=k*sc
        box(c,x-3,y-3,w0+6,h0+6,10,None,alpha(white,h*q),10)
        box(c,x-3,y-3,w0+6,h0+6,10,None,alpha(tone,h*q),6)

def clamp(t,n):
    return min(n,max(0.,t))
def title(c,i,j,t,a,d,txt):
    slide_title(c,i,t,'实拍回看')
    q=arrive(a,-.26,.59)
    label(c,f'练习  {j+1}   /   6',254,205,262,OCEAN,q,33)
    write(c,txt,426,224+10*(1-q),50,DEEP,'Bold',1372,q)
    progress(c,120,261,1680,blend(a,.12,min(2.9,d*.26)),OCEAN,q,6)
def pair(pl,c,a,r1,r2):
    for m,r in enumerate((r1,r2)):
        n,t0,crop,tag,caption,span=r
        x=514+892*m
        delay=.1+1.1*m
        q=arrive(a,delay,.59)
        if q<.001: continue
        layer(c,x,496,q,29)
        paper(c,-392,-197,784,396,q)
        tone=[OCEAN,JADE][m]
        write(c,tag,-350,-140,34,tone,'Bold',685,q)
        # Short slowed excerpt followed by a clear, still evidence frame.
        im=frame(pl,n,t0+clamp((a-delay)*.8,span))
        width=min(694.,229*crop[2]/crop[3])
        section(c,im,crop,0,-4,width,q)
        sub=arrive(a,2.35+1.12*m,.69)
        write(c,caption,0,164+(1-sub)*10,34,DEEP,'Bold',704,sub,'c')
        end(c)
    arch(c,916,493,1004,493,blend(a,.67,.79),JADE,17,8)

def compare(pl,c,a):
    # Freeze real pre-click frames from three uninstaller windows. Highlight
    # the text only after the audience has had time to choose independently.
    rows=[
     ('360 压缩',215.98,(1198,731,445,182),(1384,858,116,40),'立即卸载','别选重新安装'),
     ('好压',297.38,(1130,695,445,182),(1364,821,104,38),'开始卸载','蓝色按钮会继续使用'),
     ('360 安全浏览器',374.0,(1260,720,428,182),(1600,844,62,27),'继续卸载','先读删除资料的选项')]
    for k,(name,sec,crop,hot,verb,note) in enumerate(rows):
        x=388+k*572
        q=arrive(a,.07+k*.29,.55)
        if q<.001:continue
        u=arrive(a,2.33+k*1.38,.45)
        layer(c,x,496,q,20)
        paper(c,-270,-200,540,400,q)
        write(c,name,0,-145,37,DEEP,'Bold',493,q,'c')
        im=frame(pl,'live',sec)
        section(c,im,crop,0,-17,498,q,hot,u)
        write(c,verb,0,132+(1-u)*12,42,JADE,'Bold',470,u,'c')
        write(c,note,0,177+(1-u)*12,30,TEXT,'Medium',470,u,'c')
        end(c)
    legend(c,'换一个软件','按钮位置和颜色都可能改变。找不到明确的卸载选项，就取消并查官方帮助。',arrive(a,5.32,.56),JADE)

def decide(pl,c,a):
    p=arrive(a,.08,.61)
    layer(c,535,497,p)
    paper(c,-405,-197,810,394,p)
    write(c,'实拍里写的是「删除」',-365,-130,39,DEEP,'Bold',713,p)
    im=frame(pl,'live',373.3+clamp(a*.74,2.54))
    # The check box stays clear in the demonstration.
    section(c,im,(1376,816,230,78),0,12,704,p,(1395,845,193,28),arrive(a,1.34,.59),tone=WARM)
    end(c)
    for k,(verb,meaning) in enumerate([('删除个人数据','要留下资料，就别勾选'),('保留个人数据','要留下资料，就勾选')]):
        q=arrive(a,2.1+2.23*k,.69)
        y=395+193*k
        layer(c,1396,y,q)
        paper(c,-394,-87,788,174,q)
        write(c,'如果写着「'+verb+'」',-343,-15,37,TEXT,'Medium',701,q)
        write(c,meaning,-343,47,48,(WARM,JADE)[k],'Bold',701,q)
        end(c)
    legend(c,'先保资料','先导出重要文件并打开检查。读不懂删除范围，就取消卸载。',arrive(a,5.54,.53),JADE)

def domains(pl,c,a):
    # Keep the same emphasis until the reveal. The alternatives are strings
    # for comparison, never linked, looked up or attributed to an attacker.
    p=arrive(a,.05,.54)
    layer(c,522,499,p)
    paper(c,-391,-198,782,396,p)
    write(c,'7-Zip 项目页实拍',-342,-151,34,DEEP,'Bold',722,p)
    im=frame(pl,'site',.27+clamp(a*.74,2.66))
    section(c,im,(0,0,981,367),0,-12,675,p)
    m=arrive(a,3.86,.57)
    write(c,'先自己选，再核对',0,151,38,TEXT,'Medium',696,p*(1-m),'c')
    write(c,'核对地址    www.7-zip.org',0,151,38,JADE,'Bold',696,p*m,'c')
    end(c)
    rows=[
      ('A','7zip','-cn.com','少了数字后的短横，末尾也不同',6.35,WARM),
      ('B','www.','7-zip.org','与项目提供的网址逐字相同',4.4,JADE),
      ('C','7zip.org','.fun','少了短横，.org 后还有 .fun',8.65,WARM)]
    for k,(mark,left,right,note,wait,tone) in enumerate(rows):
        x=1378
        q=arrive(a,.32+.31*k,.53)
        h=arrive(a,wait,.52)
        layer(c,x,357+143*k,q)
        paper(c,-412,-63,824,126,q)
        write(c,mark,-358,5,39,mat.pair(TEXT,tone,h),'Bold',61,q,'c')
        ls=measure(left,46,'Bold'); r=measure(right,46,'Bold')
        start=-269
        write(c,left,start,-11,46,DEEP,'Bold',None,q)
        write(c,right,start+ls,-11,46,mat.pair(DEEP,tone,h),'Bold',None,q)
        line(c,(start+ls,1),(start+ls+r,1),alpha(tone,q*h),4,h)
        write(c,note,start,36+(1-h)*6,31,tone,'Medium',657,h)
        end(c)
    legend(c,'看完整地址','只做拼写练习。A、C 都与项目网址不符，不用打开它们验证。',arrive(a,10.54,.55),OCEAN)

def quiz(pl,c,fr):
    i=pl.i
    j,a,d=where(i,fr)
    t=fr/60
    title(c,i,j,t,a,d,[
        '压缩包图标变了，需要重新下载吗？',
        '开机就弹窗，怎样找到对应的软件？',
        '三个窗口里，哪些按钮会继续卸载？',
        '想保留资料，这个方框该不该勾？',
        '哪个地址与 7-Zip 项目提供的网址相同？',
        '重启后，怎样确认问题解决了？'][j])
    if j==0:
        pair(pl,c,a,(4,10.8,(254,390,471,266),'刚才的右键菜单','两种解压工具都加了选项',2.3),
             (4,26.0,(206,316,512,155),'再看同一文件的属性','类型还是 ZIP，打开方式改了',2.0))
        legend(c,'换任何文件','先查「属性」里的文件类型和打开方式，再用合适的工具试一次。',arrive(a,4.01,.57))
    elif j==1:
        pair(pl,c,a,(11,11.0,(538,278,403,360),'启动应用 · 查名称','记下实际发出提示的程序',1.96),
             (5,24.5,(277,277,443,303),'应用列表 · 核对全名','同品牌可能有多款产品',1.86))
        legend(c,'确定再卸载','驱动、运行库和看不懂的项目先保留。电脑由单位管理时，先找管理员。',arrive(a,4.14,.58))
    elif j==2:compare(pl,c,a)
    elif j==3:decide(pl,c,a)
    elif j==4:domains(pl,c,a)
    elif j==5:
        pair(pl,c,a,(9,11.51,(255,221,624,260),'卸载后 · 原来的 ZIP','右键菜单出现系统解压',2.15),
             (9,85.62,(257,340,579,234),'重启后 · 解出原来的文件','再打开文件，核对内容',3.3))
        legend(c,'如果又出现','重开平时用的网页，再观察开机还有没有弹窗。仍有异常就留好线索。',arrive(a,5.0,.59))
