"""Episode 13. Continuous local Zalith 2 capture, real interaction markers, no simulated controls.
Run with the course renderer's virtual environment and original card-film directory.
The file paths, demonstration capture, original tracks and effects stay outside version control.
"""
from pathlib import Path as P
import math, os, re, json,sys, subprocess as sp, tempfile, hashlib, csv, shutil
from bisect import bisect_right
from urllib.parse import unquote,quote
from types import SimpleNamespace
import cv2,numpy as np
from pen import sk,tx,measure,alpha,box,dot,line,curve,white,pic,R as rect,surface,herm,paint
import folio as mat
from render import writer

from settings import WORK as D, music, subtitle
CAP=P(os.environ['MQ_ANDROID_CAPTURE']).resolve(strict=True)
MASTER=P(os.environ['RET'])/'card-film'/'13'
BASE=P(os.environ['MQ_BASE_REVIEW'])
PRE=D/'proof';DST=D/'review';PART=D/'work'
for d in (PRE,DST,PART): d.mkdir(exist_ok=True)
src=CAP/'10C-log-sharing.mp4'; hits=CAP/'logs-path-01.json'
def sha(f):
 with open(f,'rb') as x:return hashlib.file_digest(x,'sha256').hexdigest()
assert __debug__ and sha(src)=='8ad3b6913c4b61eeb4e4f5243130712a1bce3c8272fb817318fdb92c290a3305' and sha(hits)=='c3948a604b9b3dcaaed34e64f26ebd0e084b606b752ff0da64c1f55a661cc275'
events=[q for q in json.loads(hits.read_bytes()) if q['loc']]
registry=json.loads(re.search(r'<script type="application/json" id="library">(.+?)</script>',(BASE/'Start.html').read_text('utf8'),re.S)[1])
orig=next(e for e in registry['episodes'] if e['k']=='13')
START=7083
OLD=1022
LENGTH=76*60
EXTRA=LENGTH-OLD
TOTAL=orig['frames']+EXTRA
assert orig['frames']==16992
SECOND=float(os.getenv("MQ_LOG_SECOND","270"))
blue=0xff165884;rose=0xffa03e2c;teal=0xff00746f;lime=0xff296b61
ink=0xff17353c;muted=0xff465f6b;edge=0xffc8dfe1
# Stretch only the pauses between gestures. No screen cuts, speedups, looped touches or fake desktop elements.
# local video time, onset in original recording
times=[(0,0),(5.6,3.67),(6.3,4.37),(10.0,7.031),(10.8,7.831),(14.9,10.75),(15.7,11.55),(19.75,13.97),(20.45,14.67),(23,17.20),(23.8,18.00),(31.35,22.53),(32.05,23.23),(35.6,25.97),(37.2,27.57),(41.1,29.81),(41.85,30.56),(46.6,33.45),(47.3,34.15),(51.7,37.02),(52.4,37.72),(56.1,40.41),(57.7,42.01),(60.7,44.23),(61.4,44.93),(65.25,47.78),(66.0,48.53),(70.1,51.17),(71.7,52.77),(75.63,55.02),(76,55.344)]
def raw(t):return np.interp(t,[a for a,b in times],[b for a,b in times])
def actual(t):return np.interp(t,[b for a,b in times],[a for a,b in times])
# One lesson path, two independent questions, no implication that all three logs always exist.
steps=[
 (0,0,'找出错的那一份','实例旁的齿轮','先记下报错时间','同名游戏也可能装了两份','在 Zalith 2 选中出错的游戏。','点游戏名称右边的齿轮，别点最上面的齿轮。'),
 (5.98,0,'版本概览','版本文件夹','在「快捷操作」里','「运行日志」灰着也能找','在「版本概览」找到「快捷操作」。','点「版本文件夹」，打开这份游戏的目录。'),
 (10.5,0,'看右上角','更多选项','点竖着的三个点','留意开头有点的文件夹','更新记录所在的文件夹以点开头，可能看不见。','点右上角的三个点。'),
 (15.36,0,'看方框里有没有勾','显示隐藏文件','已经打勾就保持原样','这里只改变能看到的文件','找到「显示隐藏文件」。没勾选就点一下。','已经勾选时，直接返回文件列表。'),
 (22.95,1,'闪退后','hs_err_pid…log','数字每次可能不同','先看报错里写的保存位置','只有部分 Java 崩溃会生成这种报告。','先按报错里的路径找，文件名中的数字会变。'),
 (27.5,1,'核对文件时间','hs_err_pid35201.log','这里的数字是示例','没有就先留启动器日志','这里的报告就在版本文件夹，点出错时间对应的那份。','没找到就先保留启动器日志，记下机型和渲染器。'),
 (31.96,1,'打开文件菜单','分享','先看文件名','不用移动或删除原件','在弹出的菜单里点「分享」。','下一页会列出手机上可以接收文件的应用。'),
 (36.83,1,'系统分享面板','先留在本机','未检查前别直接转发','这里按返回，继续找更新日志','先看文件名。这个面板没有保存选项，','按返回，记下刚才的文件位置。'),
 (41.35,2,'自动更新失败','.motiquies-update','开头有一个点','它也在刚才的版本文件夹里','如果是自动更新失败，回到版本文件夹。','点开 .motiquies-update，注意开头的点。'),
 (47.06,2,'先找更新记录','events.log','看更新在哪一步停下','不要动旁边的 current','点 events.log。这份文件记录更新经过。','旁边的 current 保持原样。'),
 (52.23,2,'核对第一份','分享','核对 events.log','保留更新失败的原始记录','点「分享」，确认文件名是 events.log。','这里先按返回，再找另一份日志。'),
 (57.5,2,'分享之前','检查隐私','检查账号、令牌和地址','在副本上遮住私人信息','只在副本里遮住账号、令牌和私人路径。','没看过内容，先别往群里发。'),
 (60.99,2,'再找诊断信息','support.log','有就一起保存','缺少它也可以先反馈','回到同一文件夹，点 support.log。','旧版本可能没有它，有哪份就先留哪份。'),
 (65.9,2,'核对第二份','分享','找到了 support.log','不用压缩整个游戏目录','再点「分享」。确认这次选中的是 support.log。','不用把整个游戏文件夹发出去。'),
 (71.55,3,'分享里没有保存选项','用系统文件管理器','再演示一种办法','不同手机的界面可能不同','分享面板里没有保存选项怎么办？','下面打开手机的「文件」，把日志复制到下载目录。')
]
# Top-left and size in the 1600 x 900 source. Independent of destination scaling.
targets=[
 (1.28,5.72,(1134,709,441,80)),(6.83,10.14,(164,426,186,60)),
 (11.45,15.0,(1525,11,68,72)),(16.18,22.82,(1275,519,309,80)),
 (24.6,31.46,(136,564,480,92)),(32.16,35.72,(402,505,165,73)),
 (37.56,40.88,(467,351,370,90)),(41.97,46.75,(136,107,480,92)),
 (47.73,51.83,(617,107,482,92)),(52.62,56.24,(881,478,168,75)),
 (58.03,60.5,(467,351,266,90)),(61.68,65.37,(1100,107,486,92)),
 (66.3,70.24,(1362,478,174,75)),(72.08,75.47,(467,351,286,90))
]
# Camera tracks gesture targets without distorting the recorded screen.
# (time in edit, magnification, source center)
CAM=[
 (0,1,800,450),(1,1,800,450),(2.8,1.53,1262,698),(5.45,1.53,1262,698),(6.13,1,800,450),
 (6.47,1,800,450),(8.15,1.65,260,417),(9.93,1.65,260,417),(10.61,1,800,450),
 (11.13,1,800,450),(12.95,1.47,1310,283),(15,1.47,1310,283),(16.75,1.63,1303,472),(22.55,1.63,1303,472),
 (23.57,1,800,450),(24.38,1,800,450),(26.25,1.8,370,562),(31.37,1.8,370,562),(32.67,1.73,397,447),
 (35.47,1.73,397,447),(36.93,1,800,450),(37.26,1,800,450),(38.37,1.56,685,469),(40.76,1.56,685,469),(41.39,1,800,450),(43.23,1.81,400,213),
 (46.18,1.81,400,213),(47.14,1,800,450),(48.88,1.75,866,246),(51.53,1.75,866,246),
 (52.9,1.51,876,318),(56.07,1.51,876,318),(57.58,1,800,450),(57.88,1,800,450),(58.98,1.56,685,469),(60.25,1.56,685,469),(60.96,1,800,450),
 (62.61,1.71,1250,199),(65.27,1.71,1250,199),(66.73,1.54,1269,312),
 (70.05,1.54,1269,312),(71.66,1,800,450),(71.95,1,800,450),(73.01,1.56,685,469),(75.3,1.56,685,469),(76,1,800,450)
]
def camera(t):
 i=max(0,min(len(CAM)-2,bisect_right([v[0] for v in CAM],t)-1))
 a,b=CAM[i:i+2]; f=herm((t-a[0])/(b[0]-a[0]))
 z,x,y=(a[i]*(1-f)+b[i]*f for i in range(1,4))
 w,h=1600/z,900/z
 return min(1600-w,max(0,x-w/2)),min(900-h,max(0,y-h/2)),w,h
def s(x):return herm(max(0,min(1,x)))
def text(c,word,x,y,size,col=ink,w=480,weight='Medium',align='c',q=1):
 return tx(c,word,x,y,size,col,weight,align,w,q)
def group(c,p,cx,cy,dy=15):
 c.save();c.translate(cx,cy+(1-p)*dy);u=.978+.022*p;c.scale(u,u);c.translate(-cx,-cy)
def read_vfr(src=src,nframes=454):
 # Decode once in PTS order and hold the last real image between UI changes.
 data=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','json',str(src)])
 pts=[float(x['best_effort_timestamp_time'])for x in json.loads(data)['frames']]
 assert len(pts)==nframes and pts==sorted(pts) and pts[0]==0
 pipe=sp.Popen(['ffmpeg','-threads','1','-filter_threads','1','-loglevel','error','-i',str(src),'-map','0:v:0','-vf','settb=1/60,setpts=N','-fps_mode','passthrough','-enc_time_base','1:60','-pix_fmt','bgra','-f','rawvideo','-'],stdout=sp.PIPE)
 try:
  for n in range(len(pts)):
   arr=pipe.stdout.read(1600*900*4)
   if len(arr)!=1600*900*4:raise ValueError('early capture EOF')
   picdata=sk.Image.fromarray(np.frombuffer(arr,dtype=np.uint8).reshape(900,1600,4),colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
   yield pts[n],picdata
  if pipe.wait():raise ValueError('capture decode failed')
 finally:
  pipe.stdout.close()
  if pipe.poll() is None:pipe.terminate();pipe.wait()


# Highlight positions come from the source geometry, including during a pan.
def real(c,im,t):
 x,y,w,h=64,146,1248,702
 mat.card(c,x-10,y-10,w+20,h+20,24)
 c.save()
 clip=sk.RRect.MakeRectXY(rect(x,y,w,h),16,16)
 c.clipRRect(clip,True)
 a,b,ww,hh=camera(t); k=w/ww
 pic(c,im,x,y,w,h,src=(a,b,ww,hh))
 for t0,t1,(lx,ly,bw,bh) in targets:
  if not t0<t<t1:continue
  q=s((t-t0)/.33)*s((t1-t)/.14)
  u,v=x+(lx-a)*k,y+(ly-b)*k
  pad=(1-q)*5
  for col,lw in [(white,12),(rose,6)]:
   box(c,u-pad,v-pad,bw*k+pad*2,bh*k+pad*2,14,None,col,lw,q)
 for e in events:
  if isinstance(e['loc'][0],list):continue
  dr=t-actual(e['t'])
  if not -.19<dr<.23:continue
  u,v=e['loc'];u,v=x+(u-a)*k,y+(v-b)*k
  q=s((dr+.19)/.14)*s((.23-dr)/.23)
  radius=11+22*s((dr+.08)/.31)
  dot(c,u,v,radius,None,white,8,q);dot(c,u,v,radius,None,teal,4,q)
  dot(c,u,v,5,teal,white,1.8,q)
 c.restore()

def heading(c,t):
 mat.card(c,54,22,1812,92,24)
 text(c,'13',114,83,43,blue,84,'Bold')
 line(c,(193,42),(193,95),edge,3)
 text(c,'查日志',220,81,35,ink,160,'Regular','l')
 text(c,'安卓闪退与自动更新',395,82,42,ink,547,'Bold','l')
 text(c,'Zalith 2  ·  文件为示例',1101,80,31,teal,338)
 elapsed=t+START/60-SECOND
 q=s(elapsed/.6)*s((8.5-elapsed)/.53)
 if q>0 and music("13"):
  group(c,q,1571,68,7)
  text(c,subtitle('13',0),1834,65,30,ink,520,'Bold','r',q)
  text(c,subtitle('13',1),1834,95,21,muted,528,'Regular','r',q)
  c.restore()

def right(c,t,i):
 t0,branch,kick,title,hint,extra,*_=steps[i]
 t1=steps[i+1][0] if i+1<len(steps) else 76.32
 delta=t-t0
 col=[teal,blue,teal,ink][branch]
 mat.card(c,1344,136,522,327,25)
 q=s((delta+.06)/.36)*s((t1+.01-t)/.15)
 group(c,q,1605,289,14)
 box(c,1404,162,402,52,18,0xffe9f5f4,q=q)
 text(c,kick,1605,199,30,col,380,'Bold',q=q)
 text(c,title,1605,282,50,ink,475,'Bold',q=q)
 text(c,hint,1605,346,36,col,463,'Bold',q=q)
 line(c,(1383,377),(1827,377),edge,2,q)
 text(c,extra,1605,427,30,ink,462,'Regular',q=q)
 c.restore()
 # A live path tree. The screen on the left remains unobstructed.
 mat.card(c,1344,482,522,376,25)
 on=[branch==0,branch==1,branch==2 and i==8,branch==2 and 9<=i<12,branch==2 and 12<=i<=13]
 rows=[(1380,508,444,54,'版本文件夹'),(1424,577,400,54,'闪退  ·  hs_err_pid…log'),(1424,646,400,54,'更新  ·  .motiquies-update'),(1464,714,360,54,'events.log'),(1464,782,360,54,'support.log')]
 for j,(x,y,w,h,title) in enumerate(rows):
  q=s((t+.05-j*.081)/.46)
  col=blue if j==1 else teal
  if j:
   sx,sy=((1401,561) if j<=2 else (1444,699))
   line(c,(sx,sy),(sx,y+h/2),edge,3,q)
   line(c,(sx,y+h/2),(x,y+h/2),edge,3,q)
   if on[j] or j==2 and branch==2:
    a=s((delta+.13)/.48)
    line(c,(sx,sy),(sx,sy+(y+h/2-sy)*a),col,4,q)
    line(c,(sx,y+h/2),(sx+(x-sx)*a,y+h/2),col,4,q*a)
  group(c,q,x+w/2,y+h/2,7)
  bg=col if on[j] else (0xffdff2ed if j==2 and branch==2 else 0xfff1f6f7)
  box(c,x,y,w,h,13,bg,q=q)
  text(c,title,x+17,y+38,29,white if on[j] else ink,w-32,'Bold' if on[j] or j==0 else 'Medium','l',q)
  c.restore()

def footer(c,t,i):
 t0,branch,_,_,_,_,a,b=steps[i]
 x=960;y=969
 # Keep one stable width for all subtitles, even on short cues.
 wid=1612
 q=s((t-t0+.08)/.26)
 mat.card(c,x-wid/2,891,wid,158,24)
 box(c,x-wid/2+23,914,8,112,4,blue if branch==1 else teal)
 group(c,q,x,y,6)
 text(c,a,x,953,43,ink,wid-105,q=q)
 text(c,b,x,1011,43,ink,wid-105,q=q)
 c.restore()

def frame(c,im,t):
 mat.bed(c,13,0)
 i=max(0,bisect_right([v[0] for v in steps],t)-1)
 real(c,im,t)
 heading(c,t)
 right(c,t,i)
 footer(c,t,i)
def render(mode,key='13',name='android-log-session',ft=None,source=None,nframes=454,draw=None):
 if mode not in ('proof','encode'):raise ValueError('Use proof or encode')
 dry=mode=='proof'
 order=((ft or [2.9,8.5,13.8,18.21,21,24.95,27.95,30.9,33.7,37.94,40,43.35,49.91,54.77,59,63.02,68,73]) if dry else (i/60 for i in range(LENGTH)))
 it=read_vfr(source or src,nframes)
 now=next(it);nxt=next(it)
 dst=PART/(name+'.mp4'); tmp=PART/(name+'.build.mp4')
 if not dry:proc=writer(tmp,int(os.getenv('MQ_ENCODE_THREADS','2')),crf='16',preset='veryfast')
 buf,sf,c=surface()
 try:
  for n,t in enumerate(order):
   pos=float(raw(t))
   while nxt and nxt[0]<=pos:now,nxt=nxt,next(it,None)
   (draw or frame)(c,now[1],t);sf.flushAndSubmit()
   if dry:
    if n==0:sheets=[np.full((3*369,2*656,3),244,np.uint8)for j in range(math.ceil(len(order)/6))]
    if n in (0,4,6,9,13,15):cv2.imwrite(str(PRE/(key+'-'+str(n)+'.jpg')),buf[:,:,:3],[cv2.IMWRITE_JPEG_QUALITY,95])
    a,b=divmod(n%6,2)
    sheets[n//6][a*369:(a+1)*369,b*656:(b+1)*656]=cv2.resize(buf,(656,369),interpolation=cv2.INTER_AREA)[:,:,:3]
   else:
    proc.stdin.write(memoryview(buf).cast('B'))
    if n%600==0:print('video',n,'/',LENGTH,flush=True)
 finally:
  it.close()
  if not dry:proc.stdin.close();rc=proc.wait()
 if not dry:
  if rc:raise ValueError('encoder failed')
  tmp.replace(dst)
 else:
  for i,q in enumerate(sheets):cv2.imwrite(str(PRE/(key+'-grid-'+str(i)+'.jpg')),q,[cv2.IMWRITE_JPEG_QUALITY,94])

if __name__=='__main__':
 if sys.argv[1] in ('proof','encode'):render(sys.argv[1])
 else:raise ValueError("use proof or encode")
