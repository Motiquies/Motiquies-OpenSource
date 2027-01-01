"""01D / Locate an open window on a disconnected training PC.
All visible Windows pixels come from the same, uninterrupted VLC practice take.
The arrow illustrates direction only. No synthetic cursor or window content.
"""
from field_cinema import *
FILE=SOURCE/'repair-10-windowlocator-clean.mp4'
SAFE=(202,137,2354,1280)
PARTS=[
 ('以播放器的「关于」为例',JADE),
 ('弹窗还在，先别点它',OCEAN),
 ('让弹窗和准星同时露出来',JADE),
 ('路径里还是定位工具？',WARM),
 ('按住准星，拖进弹窗再松手',JADE),
 ('看路径末尾，再核对软件名',OCEAN),
 ('只查来源，别随手结束进程',WARM),
]
# in, out are consecutive source-clock seconds, not the edit's timecode.
# Minimum hold time is subject to reading-speed and native-rate guards.
CUTS=[
 (1,380.50,381.75,5.9,(1187,674,644),(380.76,381.66),(1004,601,116,25),(),
  '弹窗先留着，别点里面的按钮。|要查来源，可以用 SoftCnKiller 里的「弹窗定位」。','这里只用 VLC 举例，不必安装'),
 (2,381.75,383.2,3.9,(1147,730,1956),(),(),(),
  '挪开挡住弹窗的窗口，露出右边的目标。','右边是 VLC 的「关于」窗口'),
 (2,383.2,385.6,3.4,(833,940,603),(383.69,385.44),(612,879,100,24),(385.22,385.44),
  '来源可信且没有安全警告，再打开工具。','这个文件无签名，拿不准就停下'),
 (2,385.6,387.42,4.5,(1375,714,938),(385.99,387.29),(1583,690,32,32),(),
  '看右边的小方框。里面像瞄准镜的图案就是准星。','先找到准星'),
 (2,387.42,388.39,3.9,(1120,726,1610),(),(),(),
  '定位窗口挡住了目标，也可以拖住顶边移到左边。','目标弹窗要露出一部分'),
 (3,388.39,389.55,4.1,(937,653,888),(388.64,389.46),(1035,668,32,32),(389.46,389.51),
  '只点一下就松手，会选中定位工具自己。','常见问题 · 松手太早'),
 (3,389.55,391.83,6.9,(833,641,712),(389.91,391.77),(612,585,229,25),(),
  '如果「路径」末尾是「弹窗定位.exe」，|说明没拖出工具窗口。重新按住准星，往外拖。','选中了定位工具自己'),
 (4,391.83,393.57,8.4,(1150,642,1356),(),(),(393.41,393.54),
  '按住鼠标左键，拖到要查的弹窗里再松手。|比如右边这个窗口，拖进去时「标题」就变成「关于」。','拖动方向示意 · 按住左键'),
 (5,393.57,399.5,6.2,(834,642,715),(394.4,399.03),(614,585,240,25),(),
  '找到「路径」这一行，从右往左看。|最后一段是 vlc.exe，记下你看到的文件名。','最后一段 · vlc.exe'),
 (5,399.5,405.8,6.5,(825,823,732),(400.32,405.29),(559,786,391,90),(),
  '往下看，产品名称是 VLC media player。|再和公司名 VideoLAN 对照，就能认出这款播放器。','核对产品名称和公司名'),
 (6,405.8,411.85,6.2,(842,680,810),(406.44,411.21),(778,678,72,22),(),
  '别点「结束进程」，可能会丢掉没保存的内容。|查到了来源，也不能据此断定它有害。','这里不用结束进程'),
]
def direction(c,j,n,desk,camera):
    """Emphasize only what is visible in the recording. The capture lacks the dragged pointer."""
    t=j/60.
    x,y,w,h=desk;ax,ay,aw,ah=camera
    def xy(X,Y):
        return x+(X-ax)*w/aw,y+(Y-ay)*h/ah
    c.save();rc(c,*desk,19)
    q=ss(t,1.11,1.67)
    show=ss(t,.79,.34)*(1-ss(t,4.65,.73))
    outline(c,desk,camera,(1035,668,32,32),show*(1-ss(t,1.51,.68)),JADE)
    outline(c,desk,camera,(560,646,127,25),ss(t,3.56,.57)*(1-ss(t,n/60-.53,.5)),JADE)
    if show>.01 and q>.01:
        a=xy(1078,674);b=xy(1181,586)
        dx,dy=b[0]-a[0],b[1]-a[1]
        g=math.hypot(dx,dy)
        dx/=g;dy/=g
        tip=(a[0]+g*dx*q,a[1]+g*dy*q)
        v=min(1.,q*3.)
        pts=[(tip[0]-v*(28*dx+y*dy),tip[1]-v*(28*dy-y*dx)) for y in [-20,20]]
        for color,width in [(0x55072d35,19),(white,14),(JADE,7.6)]:
            for r in [a]+pts:line(c,r,tip,alpha(color,show),width)
    c.restore()

def extend(a):
    if __import__('os').environ.get('MQ_PLAN_ONLY')!='1' and not FILE.is_file():
        raise FileNotFoundError(FILE.name)
    for num,(part,t,u,hold,cam,focus,rect,tap,text,state) in enumerate(CUTS,10):
        first=round(t*30);last=round(u*30)
        n=max((last-first)*2,round(hold*60),math.ceil((len(text.replace('|',''))/7.25+.49)*60))
        speed=(last-first)*2/n
        if num>10:assert first==a[-1].src1
        chapter,tone=PARTS[part]
        e=Cue(f'P{num:02}',chapter,text,f'慢放 ×{speed:.2f}' if speed<.96 else '原速',n,str(FILE),first,last,30,focus,tap,rect,SAFE,(),cam,tone,state=state,contiguous=num>10)
        if num==17:e.guide=direction
        a.append(e)
    a.append(Cue('compare','怎样看出拖对了','左边查到的是定位工具自己，右边才是播放器。|如果是你常用的软件，先到它的通知设置里关掉推广。','路径对照',522,scene='compare',state='换个弹窗，文件名也可能不同'))
    a.append(Cue('site','先分清网站通知和应用窗口','通知里写着网址？例如在 Edge 的设置里搜「通知」。|找到同一个网址，只阻止它的通知。','来源判断',522,scene='site',state='浏览器不一定是消息的来源',tone=OCEAN))

def result_pair(c,e,j):
    # The two crops have the same screen coordinates and a common baseline.
    t=j/60.
    for i,(frame,step,hint,color,end) in enumerate([
       (11711,'原地松手','选中了定位工具，重新拖',WARM,'弹窗定位.exe'),
       (11854,'在目标窗口里松手','例如这里，来源是 VLC 播放器',JADE,'vlc.exe')
    ]):
        x=69+i*914;vis=ss(t,.11+i*1.48,.74)
        if vis<.01:continue
        pos=232+(1-vis)*30
        write(c,step,x+14,pos+25,46,color,'Bold',801,vis)
        mat.card(c,x,pos+69,863,348,24,white,vis,1.1)
        camera=(552,557,439,164);desk=(x+16,pos+86,831,310)
        pic(c,source(str(FILE))(frame),*desk,vis,camera)
        outline(c,desk,camera,((732 if not i else 801),588,(82 if not i else 47),18),ss(t,.99+i*1.7,.65),color)
        write(c,end,x+13,pos+494,51,DEEP,'Bold',824,ss(t,1.03+i*1.67,.63))
        write(c,hint,x+13,pos+558,36,TEXT,'Medium',816,ss(t,1.43+i*1.85,.65))

def site_branch(c,e,j):
    # Decision diagram; no fabricated notifications or program chrome.
    t=j/60.
    write(c,'同一个浏览器，可能收到不同网站的通知',119,285,52,DEEP,'Bold',1674,ss(t,.02,.61))
    for i,(s,a,hue) in enumerate([('你在用的学校网站','保留上课提醒',JADE),('不需要的推广网站','仅阻止这个站点',WARM)]):
        k=ss(t,.53+i*.84,.62); y=391+i*210
        mat.card(c,123,y,580,146,25,white,k,1.2)
        write(c,s,413,y+93,42,DEEP,'Medium',521,k,'c')
        line(c,(704,y+72),(1089,y+72),hue,6,ss(t,.96+i*1.22,.79))
        write(c,'通知权限',896,y+43,30,TEXT,'Medium',320,ss(t,1.25+i*1.13,.64),'c')
        q=ss(t,1.61+i*1.34,.61)
        box(c,1089,y,680,146,21,alpha(mat.pair(hue,white,.886),q))
        write(c,a,1429,y+93,43,hue,'Bold',642,q,'c')
    write(c,'例如用 Edge，打开右上角的「…」→「设置」，在搜索框输入「通知」。',125,839,35,TEXT,'Medium',1686,ss(t,4.12,.71))
