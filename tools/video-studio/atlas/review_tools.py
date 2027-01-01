"""Software comparisons. Official/product icons are inputs local to the editor.
The lesson reveals and retains product names. The website handles its own interaction.
"""
from review_motion import *
from pathlib import Path
import os
from itertools import accumulate

# name, candidates present here, reasonable alternatives, simple test, narration, duration
GROUPS=(
 ('解压缩','zip360 haozip','explorer sevenzip',
  '压缩包用什么工具打开，取决于电脑上的设置。看一遍演示就能对照。',
  '这里用 360 压缩、好压和 360 浏览器举例。换成别的软件也一样，先确认用途，再决定要不要卸载。',13),
 ('浏览网页','browser360','edge chrome',
  '换浏览器前，先确认常用网址和登录方式能找回。',
  '浏览器总跳到陌生主页？先留好收藏。电脑已有 Edge，可以先试用它。需要 Chrome 时再从官网安装。',13),
 ('安全防护','safety360','windows huorong',
  '先查当前保护状态，保留一套有效的实时防护。',
  '浏览器和安全卫士是两个程序。今天只卸载选定的工具，安全软件先保留，让电脑一直有防护。',13),
 ('开机与桌面','','taskmgr settings',
  '不用的软件先卸载。保留的程序再决定是否开机运行。',
  '开机评分和提速推广可以关掉。查开机启动项用任务管理器，改桌面背景用系统设置。先别动名称不熟悉的条目。',12),
 ('PDF、图片和文本','','edge mspaint notepad',
  '先用一份普通样本试打开。能看、能标记，就不用再加工具。',
  '普通 PDF 可先试浏览器。给图片画圈用画图，记一段文字用记事本。文件能正常打开，就不必再装一套。',12.5),
 ('声音和视频','','soundrec mplay vlc',
  '碰到不支持的格式，先核实文件来源和格式。',
  '先试电脑自带的播放器。格式打不开，再考虑从 VideoLAN 官网获取 VLC，别跟着弹窗装解码器。',10),
 ('常用办公','','word excel powerpoint libreoffice',
  '已有可用的办公套件就保留，先检查授权和兼容性。',
  '先用已有的办公软件。有需要再从 LibreOffice 官网获取。安装后，先拿一份副本试试排版有没有变化。',13),
 ('笔记和计算','','onenote calculator',
  '只记几行字，用记事本就够了。需要分类整理时再选笔记软件。',
  '比如只想记一条游戏坐标，用记事本就够了。若总有桌面助手弹出来，先查清它叫什么。',11)
)
NAMES={'zip360':'360 压缩','haozip':'2345 好压','explorer':'文件资源管理器','sevenzip':'7-Zip',
       'browser360':'360 安全浏览器','edge':'Microsoft Edge','chrome':'Google Chrome',
       'safety360':'360 安全卫士','windows':'Windows 安全中心','huorong':'火绒安全',
       'taskmgr':'任务管理器','settings':'设置','mspaint':'画图','notepad':'记事本',
       'mplay':'Windows Media Player','soundrec':'录音机','word':'Word','excel':'Excel',
       'powerpoint':'PowerPoint','onenote':'OneNote','calculator':'计算器','vlc':'VLC','libreoffice':'LibreOffice'}
def icons():
    return Path(os.environ.get('REVIEW_ICONS','tool-icons'))
def prepare(i):
    i.topic='按用途找工具'
    i.fn='tools'
    i.heading=i.title='用常见工具举例，看自己需要什么'
    i.motion='compare'
    i.keys=[r[0] for r in GROUPS]
    i.durs=[round(60*r[5]) for r in GROUPS]
    i.local=[0,*accumulate(i.durs)]
    i.frames=i.local[-1]
    i.sub=[r[4] for r in GROUPS]
    return i

# These are editorial captions, never rendered into a recorded desktop. Repeated
# products can serve different purposes, so the roles belong to a cue, not a file.
# The order in each row is the same as the two icon lists in GROUPS.
_COMPARISONS=(
    ('常见软件','可选替代','只移除确定不用的工具',
     ('解压工具','解压工具','先试系统解压','特殊格式按需用')),
    ('常见软件','可选替代','先留好收藏，再换浏览器',
     ('确认能找回收藏','系统自带','需要时另装')),
    ('正在使用','考虑更换时','只保留一套实时防护',
     ('本次不卸载','先查保护状态','备选防护软件')),
    ('','','从系统工具开始',('检查启动项','更换桌面背景')),
    ('','','按文件类型选择',('查看 PDF','标记图片','编辑纯文本')),
    ('','','先试已有的工具',('录制声音','播放音视频','更多播放格式')),
    ('','','优先使用已有授权的工具',('编辑文档','处理表格','演示幻灯片','可选办公套件')),
    ('','','按实际需要选择',('整理笔记','日常计算')),
)

def _emphasis(a,d,k,n):
    # Cross the emphasis, never the labels. Leave a complete, quiet comparison
    # at the end rather than dropping the last item into the next category.
    step=(d-1.55)/n
    begin=.22+k*step
    return blend(a,begin,.56)*(1-blend(a,begin+step,.56))

def _product(c,x,key,role,color,a,d,k,n,limit):
    # Each icon and its name share an anchor. Reveal the underline from the
    # centre outwards. The text keeps a fixed width, even midway through entry.
    on=arrive(a,-.25+.085*k,.58)
    if on<.001:return
    hot=_emphasis(a,d,k,n)
    show=arrive(a,.12+k*.48,.56)
    y=464+20*(1-on)-7*hot
    rad=78+7*hot
    wash=mat.pair(color,white,.962-.045*hot)
    box(c,x-rad,y-rad,2*rad,2*rad,35,alpha(wash,on),
        alpha(color,(.11+.89*hot)*on),2+3*hot)
    size=116+12*hot-11*(1-on)
    pic(c,icons()/(key+'.png'),x-size/2,y-size/2,size,size,on)
    if show<.001:return
    name=NAMES[key]
    hue=mat.pair(color,DEEP,1-hot)
    width=show*min(limit,max(136,measure(name,35,'Bold')+32))
    baseline=600+13*(1-show)
    write(c,name,x,baseline,35,hue,'Bold',limit,show,'c')
    box(c,x-width/2,baseline+11,width,4,2,alpha(color,show*(.18+.65*hot)))
    if role:
        sub=arrive(a,.27+k*.48,.48)
        write(c,role,x,655+9*(1-sub),30,TEXT,'Medium',limit,sub,'c')

def _gallery(c,j,a,d,board):
    _,was,now,_,_,_=GROUPS[j]
    left,right,_,roles=_COMPARISONS[j]
    tone=JADE if was else OCEAN
    q=board
    slots=[]
    if was:
        # Two stable boards make the old / alternative relationship legible
        # even when all four products are visible at the same time.
        for cx,names,hue,kind in ((489,was.split(),WARM,left),(1431,now.split(),JADE,right)):
            layer(c,cx,476,board,23)
            paper(c,-387,-212,774,424,board)
            label(c,kind,0,-152,291,hue,q,33)
            end(c)
            if len(names)>1:
                line(c,(cx,393),(cx,645),alpha(mat.pair(hue,white,.83),q),2,arrive(a,0,.48))
            for m,key in enumerate(names):
                slots.append((cx+(m-(len(names)-1)/2)*373,key,hue,336 if len(names)>1 else 547))
        # A stationary relation line connects the two boards.
        line(c,(879,470),(1041,470),alpha(mat.slate,.31*board),4,arrive(a,.14,.56))
        label(c,'对照',960,470,108,mat.slate,q,29,SNOW)
    else:
        names=now.split()
        width={4:405,3:535}.get(len(names),665)
        for k,key in enumerate(names):
            x=960+(k-(len(names)-1)/2)*(width+34)
            layer(c,x,476,q,14)
            paper(c,-width/2,-212,width,424,q)
            label(c,roles[k],0,-145,294,tone,q,34)
            end(c)
            slots.append((x,key,tone,width-53))
    for k,(x,key,hue,limit) in enumerate(slots):
        _product(c,x,key,roles[k] if was else '',hue,a,d,k,len(slots),limit)

def presenter(c,i,t,j,a,d):
    title,was,_,note,_,_=GROUPS[j]
    tip=_COMPARISONS[j][2]
    slide_title(c,i,t,'图标对照')
    tone=JADE if was else OCEAN
    board=arrive(t,0,.45)
    q=arrive(a,-.11,.36)*blend(d-a,0,.13)
    label(c,f'{j+1:02}   /   {len(GROUPS):02}',208,191,203,tone,board,33)
    write(c,title,354,207+9*(1-q),52,DEEP,'Bold',756,q)
    write(c,tip,1805,202,35,TEXT,'Medium',590,q,'r')
    # Exchange entire rows together. Never cross-fade text, switch only one
    # half of a comparison, or leave a pair of blank boards between cues.
    if j and a<.44:
        prev=j-1
        u=blend(a,-.28,.72)
    elif j+1<len(GROUPS) and d-a<.28:
        prev=j
        u=blend(a-d,-.28,.72)
    else:
        prev=None
    if prev is None:
        _gallery(c,j,a,d,board)
    else:
        for k,dy in ((prev,-488*u),(prev+1,488*(1-u))):
            c.save()
            c.clipRect(R(0,230,1920,496))
            c.translate(0,dy)
            span=GROUPS[k][-1]
            _gallery(c,k,span if k==prev else a if j==k else 0.,span,board)
            c.restore()
    legend(c,'怎样选',note,q,tone)
