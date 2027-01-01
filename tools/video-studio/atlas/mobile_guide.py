"""Mobile, onboarding, voice and video settings edits for the reader edition.

The capture clock is authoritative. Cue IDs here refer to (source chapter, source
shot), not the ordinal in the new route. Only instructional overlays are edited.
"""
from dataclasses import dataclass, replace
from functools import wraps
from types import FunctionType
from pen import (R, box, curve, centered, dot, line, tx, pic, sk, loadpic, white, alpha, mix)
from choreography import arrive, glide, words
import cinema
import folio as mat
from care import Notice

@dataclass(frozen=True)
class Change:
    title: str
    captions: tuple
    keys: tuple

def edit(title,*captions,keys=()):
    return Change(title, captions, keys)

# care.marked() looks up an entire SRT cue. A rewrite of a warning must
# register the new wording too, otherwise the safety panel silently disappears.
_NOTICES={}
def notice(kind,label,one,two):
    record=Notice(kind,label,one,two)
    _NOTICES[record.subtitle]=record
    return record.subtitle

EDITS={
'06':{
 (2,10):edit('手机要看两种空间',
    '「关于手机」里看运行内存。它给正在运行的应用用，别把扩展内存算进去。',
    '「存储」里看可用空间。下载和安装都要占地方，建议至少空出 10 GB。'),
 (2,11):edit('再看手机架构',
    '建议用 64 位 ARM 安卓系统。下载页上的 arm64-v8a 就是对应的安装包。',
    '不确定时查手机厂商的机型资料，或提供机型名称请人帮忙。游戏分配多少内存，先沿用默认设置。'),
 (6,1):edit('在手机上下载',
    None,'按官网当前版本选「标准 ZIP」，保留原文件。下载失败看 12，安全软件拦截看 11。'),
 (6,2):edit('安装两个 APK，再导入 ZIP',
    '下载把文件存到手机上。名字末尾的 .apk 表示安装包，点开前两个分别安装。',
    '第三个以 .zip 结尾，里面装着整合包资料。留给启动器直接导入，不用先解压。'),
 (6,3):edit('从「下载」找到这三个文件',
    '打开「文件管理」，找「下载」或 Download。没找到就从浏览器的下载记录查保存位置。',
    '先点名字带 Zalith 的 APK。只见到一串文件夹时，先返回，重新找原来的下载文件。'),
 (6,10):edit('选官网下好的标准 ZIP',
    '选文件名含 CurseForge、结尾是 .zip 的那一行。请按官网当前版本找。',
    '选不到？查下载是否完成，点的是文件还是解压出的文件夹。需要重下看 12。',
    keys=('按官网当前版本找','选 CurseForge.zip 文件')),
 (6,11):edit('实例就是单独装好的一份游戏',
    '实例名用默认的 Motiquies 就行。它只帮你选游戏，和进服用的玩家名无关。',
    '已有同名游戏就给新实例换个名字，再点「确认」。先留下旧游戏，导入原资料看 10B。',
    keys=('名称用于区分每份游戏','同名时先换新实例的名字')),
 (6,12):edit('还要再下载一次吗',
    '刚才的 ZIP 有一份文件清单。启动器会照着它继续下载游戏和模组，先留在这个页面。',
    notice('check','红字先截图','下载完成就回主页，出错时别删原实例。','文件下载失败看 12A，闪退看 12B。')),
 (6,13):edit('账号选人，实例选游戏',
    '点头像。正版用有 Java 版的微软账号登录，离线账号用自取的玩家名。两种进服都要联网。',
    '点下方名字，选刚装好的那份游戏。以后升级，实际版本看游戏主菜单左下角。'),
 (6,21):edit('默认能用就跳过内存调整',
    '先沿用默认分配。能正常启动，就直接回主页，不用跟着改。',
    '确需手调且这里变灰，先勾行尾的框。',
    keys=('正常运行就保持默认','只有手动调整时才勾选')),
 (6,22):edit('需要手调时，先记下原值',
    '点右边带 MB 的数字可以手动输入。先记住原值和这一行有没有打勾。',
    '游戏和其他应用共用手机的运行内存。分得太多，安卓也可能把正在玩的游戏关掉。'),
 (6,23):edit('4096 只是举例',
    '以 8 GB 运行内存的手机为例，有余量才试 4096 MB。只打这四个数字。',
    '点「确认」。如果反而容易闪退，恢复原来的数值和勾选状态。详细排查看 12B。',
    keys=('8 GB 手机的试调示例','只输入数字，不打单位')),
 (6,24):edit('最后检查一遍','核对 Java 21。没手动调整内存也可以继续。','点左上角小房子回主页。以后想换触控按键，在「版本配置」找「控制布局」，详细操作看 08。',
    keys=('Internal-21','默认分配也可以继续')),
 (6,27):edit('先看加载进度',None,
    notice('stop','闪退先别重开','按 13 导出当次日志，再看 12B。','先别清除应用数据，以免丢失资料。')),
 (6,28):edit('核对安卓主菜单',None,None,keys=('左下角核对实际版本','接下来检查触控方式')),
},
'07':{
 (7,1):edit('熟悉 MC，首次来本服看 07',
    '会玩 MC，第一次来本服？跳过 01 至 06。从官网「加入」选 QQ 门户群或 Discord。',
    '选线路，绑定一次，再回游戏登录。已绑定的老玩家不用重绑，更新直接看 10。',
    keys=('先选 QQ 或 Discord','选线路、绑定、登录')),
 (7,3):edit('玩家名和实例名可以不同',
    '启动器头像旁选中的账号决定你是谁。下面的实例名帮你分清要打开哪一份游戏。',
    '离线账号也能进服，仍要联网。换设备或重装时，沿用原来的玩家名和大小写。'),
 (7,5):edit('左边看线路，右边比延迟',None,None,
    keys=('不同地名进入同一个世界','先比较右边的毫秒数')),
 (7,6):edit('先选线路，再点「加入服务器」',
    None,'选中后，点底部第一个「加入服务器」。旁边的「直接输入地址」只在需要自己填地址时用。'),
 (8,2):edit('复制到游戏所在的设备',
    '点「复制绑定指令」。整句话会暂存在这台设备的剪贴板里，画面不变也可能已复制。',
    '电脑复制后，手机通常不会自动收到。换设备发消息，就留着游戏画面，照着自己输入。',
    keys=('同一台设备可以粘贴','换设备时照着输入')),
 (8,3):edit('电脑玩、手机发，照着输入',
    '输入英文斜杠和小写 mc，空一格打 bind，再空一格，输入自己游戏里显示的六位数字。',
    notice('check','只发绑定指令','只发这一行，不加标点。','QQ 正式群或 Discord 的 #bot-calls 选一个就够。'),
    keys=('从斜杠开始，留两个空格','示例数字要换成自己的')),
 (8,4):edit('同一台电脑可以直接粘贴',None,None),
 (8,5):edit('QQ 绑定发到正式群',
    '先看 QQ 的做法。如果用 Discord，直接看下一个片段。游戏和聊天在同一台手机，切到 QQ。',
    '在「消息」里点开「动静交映 MC 服务器」正式群。别发到门户群，也别私聊。',
    '同一台手机就长按输入框，点「粘贴」。电脑上玩、手机上发，就照着游戏里的指令输入。',
    '核对数字和两处空格再发送。等机器人「琉光CaS」回复，检查「绑定成功」后面是不是你的玩家名。',
    keys=('点开 QQ 正式群聊','核对琉光CaS 的回复')),
 (8,6):edit('Discord 发到 #bot-calls',None,None,
    '同一台设备就粘贴，换设备就手动输入整行。只用自己刚拿到的数字，别抄别人的。',
    None),
 (8,7):edit('过期就取新码，成功就重连',
    None,'没回复，核对群或频道和两处空格。提示已绑定别人就先停，找管理员核查。',
    None,None),
 (8,10):edit('第一次设置本服密码',
    '出现绿色「请注册」就要设本服专用密码。先确认现在打开的是游戏里的聊天框。',
    notice('stop','别用常用密码','别填绑定码，也别用微软或 QQ 的密码。','注册和登录指令只在游戏里输，别发到群里。')),
 (8,16):edit('试着走两步',None,
    notice('stop','忘了先求助','超过五分钟就重连。忘记密码请看群公告，','找管理员协助，不要发新旧密码。')),
},
'08':{
 (9,3):edit('手机移动和转头',None,'在空白处拖动转头。屏幕按键可以重新安排，稍后用 V 键带你看一遍。'),
 (9,4):edit('物品栏和机械动力背包',
    '按 E 打开或收起物品栏。机械动力背包默认按 X。V 用来打开语音菜单。',
    None,keys=('E 打开物品栏，X 打开背包','底部是快捷栏')),
 (9,8):edit('看懂一张配方',None,'左边原料，中间是锅，右边是成品。留意水桶和碗。网上说法不同，以游戏里的 JEI 为准。'),
 (9,9):edit('手机怎么加一个 V 键',
    '在 Zalith 设置里点「控制管理」，编辑所用布局。选控件层，添加一个按键。',
    '在「点击事件」里选「按键」，把触发键值设为 V。预览，保存，回游戏试。',
    keys=('控制管理 → 编辑控制布局','点击事件 → 按键 → 键值 V')),
 (9,11):edit('语音可选，按 V 打开菜单',
    '默认按 V 打开语音菜单。首次使用点「继续」。只打字就点「取消」，不用开麦。',
    '选择「按键通话」，只在按住通话键时传出声音。选「音量触发」会在周围声音够响时自动传出。',
    '按 V 回到菜单，点左边「设置」可调设备和音量。旧实例保留的按键可能不同。',
    '按键通话默认按住 F1 说话，松开就停。有冲突先查「选项、按键控制、按键绑定」里的通话键。',
    keys=('V 打开语音菜单','先选择通话方式','V 回到语音菜单','按住 F1 说话，松开停止')),
},
'09':{
 (10,2):edit('看得多远，哪里还在运转',
    '地形像一块块拼图。渲染距离决定周围画多少块。先试 8 个区块，卡顿再调低。',
    '模拟距离影响单人世界里多远的生物等会继续活动，先试 6 个区块。进服时由服务器决定。'),
 (10,3):edit('先分清两类设置',None,'「优化设置」调整游戏怎么算，「功能开关」决定要用哪些功能。安卓还多一栏「轻量模式」。'),
 (10,4):edit('平均帧率高，为什么还会卡',
    '一帧就是一张画面。两边每秒都有六帧，左边有一张停了半秒，看起来就卡了。',
    '让游戏把耗时的工作分开做，能缩短等下一帧的时间。调整后，回到同一地点转身比较。'),
 (10,6):edit('错开工作有什么代价',
    '让纹理和粒子轮流更新，可以少挤在同一帧。代价是部分动画可能稍晚显示。',
    '地图刷新时卡，可分开试平滑地图写入和小地图雷达错峰。它们不会开启服务器地图同步。'),
 (10,8):edit('隐藏进度和停止下载分开管',
    '关「显示地图同步进度」只会收起提示。正在传的地图数据仍可能继续下载。',
    '要真正停止下载，进服后按 Esc，点「服务器地图下载」，再点「停止同步 / 预载」。'),
 (10,12):edit('整套预设，或自己挑',
    '预设会一次改动几项。只想改其中一项，就点下方「自选优化」，逐个决定。',
    '轻量模式保留视频设置里的帧率上限。下方开关只决定主菜单上要不要显示快捷入口。'),
 (10,13):edit('先选一项，应用后比较',
    '视距决定看多远，群系混合影响草地颜色过渡。还可以少显示粒子，关云、实体阴影或光影。',
    '底下一排分别管远景绘制、远景同步和地图刷新。点「应用」，回到上一页再确认更改。'),
 (10,16):edit('只补一次周围的地图',
    '把地图想成一张张方格纸。每个区域边长 512 格，半径 0 只下载自己所在的那一张。',
    '半径 1 连周围八张一起下。点「预载周边」只下载这一次，会替代持续同步。'),
 (10,19):edit('地图预载要私聊机器人',
    notice('stop','预载别发群','下载地图用原来绑定的 QQ 或 Discord 账号。','把刚复制的指令私聊发给机器人。'),
    '别发到群里，也别替别人确认。收到回复后两分钟内回游戏，点「验证并下载」。'),
 (10,21):edit('先查图层和下载范围',None,
    notice('check','别删路标','同一张地图还有空白？核对下载半径。','再查同步进度，保留原地图和路标。')),
},
'12B':{
 (12,11):edit('安卓下载版本信息失败',None,
    '改过下载源就记下原值，试试「自动」。还失败就按 13 反馈首条报错，遮住账号和链接中的令牌。',
    keys=('保留旧实例和存档','检查资源平台下载源')),
 (12,12):edit('先核对游戏和 Java 版本',None,
    '例如 Minecraft 1.21.1 要搭配相应的加载器和 Java。加过模组，可以用未改动的实例对照。',
    keys=('先看 Java 和游戏版本','用主菜单左下角核对')),
 (12,13):edit('报错写着 Java heap space',
    'Java 堆是游戏能用的一部分运行内存。日志里的 -Xmx 是上限，2048M 约为 2 GB。',
    '对照版本配置和日志。例如 4096 MB 是给游戏的上限，不能照抄别人的数值。要改时看 06。'),
 (12,14):edit('低内存兼容与轻量模式不同',
    '游戏分到的内存上限不超过 3584 MiB 时，会推迟创建部分索引，并暂停单人远景主动预生成。',
    '这是自动处理，不用刻意调小内存。手动减少画面负担的「轻量模式」在视频设置里，见 09。'),
 (12,16):edit('分辨率越高，画的像素越多',None,
    '记下原值，再试 60%。画面会变软，这项也会影响其他实例。没有改善就恢复原值。'),
 (12,17):edit('远景反复报错',
    '反复提示 Client level loading failed，先截图。到「功能开关」关闭「DH 远景与同步」。',
    notice('stop','别删地图','点「Apply」应用，再重新进服。','保留已有地图数据，仍然报错请按 13 反馈。'),
    keys=('留好首次报错，再关远景','应用更改，再进服试试')),
 (12,18):edit('进单人或多人游戏闪退',
    notice('stop','别乱删模组','记下闪退时间。打开出错实例的「快捷操作」，','找日志和崩溃报告，导出方法看 13。'),
    '写清是单人还是多人。如果看到 Rapier3D.loadLibrary，请附上手机型号、架构和渲染器名称。',
    keys=('保留出错时的记录','核对使用中的渲染器')),
},
}

def _revise(it):
    change=EDITS.get(it.episode,{}).get((it.ch,it.index))
    if change:
        if len(it.sub)!=len(change.captions):
            raise ValueError((it.episode,it.ch,it.index,len(it.sub),len(change.captions)))
        it.heading=it.title=change.title
        it.sub=[old if new is None else new for old,new in zip(it.sub,change.captions)]
        if change.keys:it.keys=list(change.keys)
    return it

def _bind_chat():
    """Keep the privacy-preserving mock chat and remove the made-up bot avatar."""
    import conversations as chat
    if getattr(chat.room,'mobile_guide',False):return
    def author(c,s,*args,**kwargs):
        return chat.tx(c,'琉光CaS' if s=='服务器助手' else s,*args,**kwargs)
    def avatar(c,x,y,r,name,*args,**kwargs):
        if name=='M':return
        return chat.avatar(c,x,y,r,name,*args,**kwargs)
    original=chat.room
    # Scope the replacement to the bot reply in the labelled example. The
    # game captures, Discord app name and all original interaction clocks stay intact.
    scope=dict(original.__globals__,tx=author,avatar=avatar)
    chat.room=FunctionType(original.__code__,scope,original.__name__,
                           original.__defaults__,original.__closure__)
    chat.room.mobile_guide=True

def install():
    """Run once after trail_plan loads and before activating a route."""
    import trail_plan, care
    notices=care.directory()[1]
    for text,value in _NOTICES.items():
        if notices.setdefault(text,value)!=value:
            raise ValueError('Another guide has a different safety notice for '+text)
    if getattr(trail_plan.revise_item,'mobile_guide',False):return
    first=trail_plan.revise_item
    @wraps(first)
    def revise(it):
        return _revise(first(it))
    revise.mobile_guide=True
    _bind_chat()
    _update_annotations()
    trail_plan.revise_item=revise

# Current screenshots are raw game captures. In particular, routes.png was taken
# with no server ping; the network measurement uses an actual earlier capture.
_CURRENT='../../current/'
_VOICE='../../MC-demo/screenshots/'
_BLUE=0xFF215B90
_GREEN=0xFF087C78
_AMBER=0xFFA25321

def _update_annotations():
    import sequences as seq
    def rewrite(k,n,src=None,**changes):
        arr=seq.ANNOTATIONS[k]
        item=arr[n]
        if src:
            changes['view']=replace(item.view,**src)
        arr[n]=replace(item,**changes)
    # Never open the memory slider while explaining CPU architecture.
    # Lead with the ARM64 link of the actual Android guide instead.
    old=seq.ANNOTATIONS[2,11][1].view
    rewrite((2,11),0,dict(name=old.name,rect=old.rect,lens=old.lens,title='安卓下载页'),
        title='从手机厂商的资料核对',label='64 位 ARM',tag='安装前',fraction=0,
        lines=('确认手机支持哪类安装包','这里选 arm64-v8a','只查运行内存还不够'))
    rewrite((2,11),1,title='看机型，别公开设备编号',label='不确定就先问',
        lines=('告诉管理员手机型号','不发序列号或 IMEI','游戏内存先沿用默认值'))
    rewrite((2,10),1,lines=('在设置里搜索「存储」','核对剩余可用空间','下载和安装都要空间'))
    rewrite((7,3),0,lines=('这是玩家名','下方是这份游戏的名称','进服时用玩家名'))
    rewrite((9,11),2,dict(name=_CURRENT+'voice.png',rect=(377,324,149,40),lens=(302,242,521,246)),
        title='进游戏后再按 V',label='设置',tag='3.5.1 实拍',
        lines=('左上角进入语音设置','切换设备和通话方式','改过键就看按键绑定'))
    rewrite((12,11),1,dict(rect=(25,112,144,63),lens=(0,0,523,338)),
        title='资源平台下载源',label='先记下原值',
        lines=('改过时可以试试「自动」','只提供站点名和文件名','不要发带令牌的网址'))
    rewrite((12,12),0,dict(name='surround/mobile-memfinal.png',rect=(163,388,353,109),
          lens=(82,262,1213,450)), title='Zalith 的版本配置',label='64 位 Java 21',
          tag='安卓实拍',lines=('检查正在使用的游戏','Java 可选 Internal-21','如有闪退先留日志，见 13'))
    rewrite((12,14),1,title='视频设置 → Motiquies',label='轻量模式',
        lines=('左边找到「轻量模式」','在「画面预设」里选择','详细操作看 09'))
    rewrite((12,18),0,dict(name='stills/shot-13-08.png',begin=0,end=0,
        rect=(30,314,437,69),lens=(0,178,643,219)),tag='安卓实拍',
        title='实例设置 → 快捷操作',label='先找这次的记录',
        lines=('先留好当时的日志','有崩溃报告就一并保留','导出和遮挡隐私见 13'))

@dataclass(frozen=True)
class Window:
    """A real screen and a legal camera aperture in native pixels.

    The user sees only this screen, at its actual aspect ratio. Source coords
    remain authoritative through motion; targets and images share ONE transform.
    """
    file:str
    rect:tuple
    aperture:tuple=None
    lens:tuple=None
    delay:float=.18

def _real(c,w,age,slot=cinema.S,left=100,accent=_GREEN,animate=True):
    img=loadpic(w.file)
    x,y,width,height=w.aperture or (0,0,img.width(),img.height())
    assert 0<=x and 0<=y and width>0 and height>0 and x+width<=img.width() and y+height<=img.height(),w
    focus=(w.rect[0]-x,w.rect[1]-y,*w.rect[2:])
    assert cinema.inside(focus,(0,0,width,height),m=0),w
    lens=None if not w.lens else (w.lens[0]-x,w.lens[1]-y,*w.lens[2:])
    start=cinema.aspect(width,height,slot)
    end=cinema.camera(width,height,focus,lens,slot,cap=2.83)
    q=glide((age-w.delay)/1.36) if animate else 1.
    pose=cinema.blendpose(start,end,q)
    vx,vy,vw,vh=cinema.visible(pose,width,height,slot)
    s,ox,oy=pose
    radius=min(23,vh*.091,vw*.054)
    mat.card(c,vx-4,vy-4,vw+8,vh+8,radius+4,white,1.,1.14)
    c.save()
    try:
        c.clipRRect(sk.RRect.MakeRectXY(R(vx,vy,vw,vh),radius,radius),True)
        pic(c,img,ox,oy,width*s,height*s,src=(x,y,width,height))
    finally:c.restore()
    ring=cinema.place(pose,focus)
    enter=age-(.58 if animate else .13)
    op=arrive(enter,0,.27)*glide(left/.3)
    if op and cinema.inside(ring,slot):
        cinema.atom(c,*ring,enter,op,accent)
    return ring

def _guide(c,i,age,mode,headline,notes,highlight,accent=_GREEN):
    """The next action is visible at rest; rows advance on the same clock as the lens."""
    a=arrive(age,0,.38)
    x=1226+22*(1-a)
    mat.card(c,x,169,625,146,28,white,a,1.11)
    words(c,tx,age,mode,x+31,219,30,accent,'Medium','l',560,wait=.04)
    words(c,tx,age,headline,x+31,284,48,mat.deep,'Bold','l',565,wait=.1)
    gap=13
    h=min(160,(505-gap*(len(notes)-1))/len(notes))
    for k,(title,caption) in enumerate(notes):
        delay=.13+k*.11
        a=arrive(age,delay,.42)
        if a<.001:continue
        weight=max(0,1-abs(highlight-k))
        xx=x-11*weight*a
        y=337+k*(h+gap)+15*(1-a)
        mat.card(c,xx,y,625,h,25,white,a,.7+.42*weight)
        box(c,xx,y,625,h,25,None,alpha(accent,.80*weight*a),3.6)
        box(c,xx+22,y+h*.5-33,66,66,18,alpha(mat.pair(accent,white,.91-.03*weight),a))
        centered(c,str(k+1),xx+55,y+h*.5,36,accent,'Bold',60,a)
        words(c,tx,age,title,xx+110,y+h*.48,39,mat.deep,'Bold','l',483,
              wait=delay+.045,lift=7,op=a)
        words(c,tx,age,caption,xx+110,y+h*.48+45,31,accent if weight>.6 else mat.slate,
              'Medium','l',485,wait=delay+.1,lift=7,op=a)

_PANEL=(65,150,1110,705)

def _single(pl,c,fr,w,tag,hint=None,continuous=False):
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    mat.bed(c,i.ch,t)
    if continuous:age,span=t,i.frames/60
    _real(c,w,age,left=span-age)
    mat.head(c,i,i.heading,hint or i.keys[min(j,len(i.keys)-1)],i.role,tag,t,0,fr/i.frames)

def _voice(pl,c,fr,w):
    """The older keybinding capture has an F9 row outside both allowed crops."""
    import sequences as seq
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    n=seq.ANNOTATIONS[pl.k][j]
    mat.bed(c,i.ch,t)
    _real(c,w,age,seq.LEFT,left=span-age)
    seq.layout_note(c,i,age,n,span)
    mat.head(c,i,i.heading,i.keys[min(j,len(i.keys)-1)],i.role,n.tag,t,0,fr/i.frames)

def _controls(pl,c,fr):
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    mat.bed(c,i.ch,t)
    if not j:
        turning=2.28
        if age<turning:
            frame=Window('surround/mobile-updated.png',(1502,7,65,48),
                         lens=(770,0,830,480),delay=.02)
            _real(c,frame,age,_PANEL,left=turning-age)
        else:
            frame=Window('stills/shot-12-16.png',(19,693,106,86),
                         lens=(0,470,650,420))
            _real(c,frame,age-turning,_PANEL,left=span-age)
        _guide(c,i,age,'Zalith Launcher 2 · 设置入口实拍','要改手机上显示的键',
               (('点主页右上角齿轮','先退出游戏，回到启动器'),
                ('左侧找「控制管理」','和上方的「控制设置」分开'),
                ('编辑控制布局','在使用的布局中选一个控件层')),
               glide((age-2.22)/.48)+glide((age-5.)/.46))
    else:
        if age<4.29:
            _real(c,Window('stills/shot-12-16.png',(19,693,106,86),
                            lens=(0,553,908,342)),age,(66,160,1102,392),
                  left=4.29-age,animate=False)
        else:
            _real(c,Window('surround/mobile-memfinal.png',(155,197,1420,96),
                         aperture=(0,0,1600,518)),age-4.29,(66,160,1102,392),left=span-age)
        _guide(c,i,age,'编辑路径示意 · 以 V 为例','新增一个按键',
               (('添加按键，打开点击事件','只写按钮文字不会发出按键'),
                ('按键 → 添加新的触发键值','选择 V，与游戏里的绑定一致'),
                ('预览并保存','在版本配置中选用保存的布局')),
               glide((age-1.87)/.45)+glide((age-4.54)/.43))
        # This is an explanatory chain outside the real screen. No editor
        # dialog or successful gesture is manufactured.
        for k,(text,label,w) in enumerate((('轻触','屏幕上的键',317),('V','触发键值',197),('语音菜单','游戏收到按键',365))):
            x=(77,498,795)[k]
            if k:
                u=arrive(age,.55+(k-1)*1.42,.83)
                line(c,(x-109,690),(x+4,690),alpha(_GREEN,.78),6,u)
            a=arrive(age,.18+k*.22,.5)
            on=glide((age-k*1.42-.6)/.5)
            y=594-12*on+16*(1-a)
            mat.card(c,x,y,w,211,28,white,a,.8+.36*on)
            box(c,x,y,w,211,28,None,alpha(_GREEN,.55*on*a),3)
            words(c,centered,age,text,x+w/2,y+81,52,_GREEN,'Bold',w-34,op=a,wait=.21+k*.22)
            words(c,centered,age,label,x+w/2,y+155,33,mat.deep,'Medium',w-30,op=a,wait=.28+k*.22)
    mat.head(c,i,i.heading,i.keys[j],i.role,'入口实拍' if not j else '路径示意',t,0,fr/i.frames)

def _label(c,t,txt,x,y,w,hue,wait=0,sz=40):
    words(c,centered,t,txt,x,y,sz,hue,'Bold',w,wait=wait,lift=12)

def _map_grid(pl,c,fr):
    """One grid, two different scales. Map tiles must not imply chunk dimensions."""
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    distance=pl.k==(10,2)
    mat.bed(c,i.ch,t)
    if distance:
        # The captured menu contains the two 8/6 values and their actual labels.
        # A matching pair of footprints conveys the conceptual difference.
        w=Window('stills/shot-10-02.png',(494,138+54*j,1320,49),
                 aperture=(0,125,1920,294),lens=(458,127,1448,260))
        top='单人世界示意'
        sub='渲染距离' if not j else '模拟距离'
        title=('看见哪些区块','哪些区块仍在活动')[j]
        note=('以玩家为中心，向外看 8 个区块','单人示例设为 6，联机由服务器决定')[j]
        hue=(_BLUE,_GREEN)[j]
    else:
        w=Window('stills/shot-10-16.png',((33,115,1080,60),(33,187,348,60))[j],
                  lens=(0,60,1146,332))
        top='周边预载范围示意'
        sub='半径 0' if not j else '半径 1'
        title='只下所在区域' if not j else '再加外圈八个区域'
        note=('右图演示半径 0，左边实拍设为 1','3 × 3 共九个，下载一次就停')[j]
        hue=(_BLUE,_GREEN)[j]
    mat.head(c,i,i.heading,sub,i.role,'范围示意',t,0,fr/i.frames)
    _real(c,w,age,(69,155,1114,487),left=span-age)
    ramp=arrive(age,.18,.5)
    mat.card(c,69,680+12*(1-ramp),1114,153,26,white,ramp,1.02)
    _label(c,age,title,626,734,1038,hue,.2,44)
    words(c,centered,age,note,626,794,34,mat.slate,'Medium',1030,wait=.28)
    u=arrive(t,.05,.6)
    mat.card(c,1224,147+17*(1-u),623,698,35,white,u,1.13)
    _label(c,t,top,1536,201,558,mat.deep,.16,34)
    rad=8 if distance else 1
    pitch=28.1 if distance else 150.
    for yy in range(-rad,rad+1):
        for xx in range(-rad,rad+1):
            ring=max(abs(xx),abs(yy))
            x=1536+pitch*xx
            y=501+pitch*yy
            a=arrive(t,.24+.08*ring,.58)
            if a<.002:continue
            if distance:
                on=arrive(t,1.09+.25*ring,.75)
                wash=arrive(age,.28+.25*ring,.81) if j and ring<=6 else 0
                color=mat.pair(0xFFDBEAF4,_BLUE,on*.75)
                color=mat.pair(color,_GREEN,wash)
                w=(pitch-3.4)*(.52+.48*a)
                box(c,x-w/2,y-w/2,w,w,4,alpha(color,a))
            else:
                k=(yy+1)*3+(xx+1)
                on=arrive(age,.3+.27*k,.64) if j and ring else float(not ring)*arrive(t,.7,.54)
                w=(pitch-11)*(.82+.18*a)
                color=mat.pair(0xFFF1F6FA,_GREEN if ring else _BLUE,on)
                box(c,x-w/2,y-w/2,w,w,17,alpha(color,a),alpha(0xFFD9E3EB,a),1.5)
                if not ring:
                    centered(c,'你在这里',x,y,27,white,'Bold',121,on)
                elif on>.01:
                    curve(c,[(x-21,y),(x-7,y+13),(x+20,y-13)],white,5,on)
    if distance:
        a=arrive(t,.51,.56)
        dot(c,1536,501,10,_AMBER,alpha(white,a),3,a)
        # Only a schematic, not a server render diagnostic.
        _label(c,age,'橙点是你 · 每格代表一个区块',1536,790,548,hue,.23,31)
    else:
        _label(c,age,'每个区域边长 512 个方块',1536,785,551,hue,.23,32)

def _frames(pl,c,fr):
    """Play the same two source seconds with two frame-pacing schedules.
    Both tracks present the exact same number of distinct captured samples.
    The track's elapsed time and the currently shown frame have different clocks.
    """
    from reel_room import widescreen
    from choreography import group
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    mat.bed(c,i.ch,t)
    second=i.local[1]/60
    exit=glide((t-second+.06)/.56)
    # The overlay and its frames leave as a single composited layer.
    if exit<1:
        group(c,1-exit,0,-28,anchor=(960,486),scale=.026)
        q=max(0,min(359,fr-20))
        sec=q//180
        now=q%180/3
        for side,(title,hue,times) in enumerate((
             ('中间停了半秒',_AMBER,(0,5,10,40,45,50)),
             ('每隔六分之一秒换一张',_GREEN,(0,10,20,30,40,50)))):
            x=66+side*909
            a=arrive(t,.025+.055*side,.32)
            idx=max(0,sum(n<=now for n in times)-1)
            sample=times[idx]
            group(c,a,(1-2*side)*-36,21,anchor=(x+440,500),scale=.026)
            mat.card(c,x,148,878,692,28,white,1,1.1)
            words(c,tx,t,title,x+27,213,37,hue,'Bold','l',512,wait=.08+.06*side)
            # No fake game controls. Both panes use a clean clip of the same walk.
            tx(c,'每秒 6 帧',x+842,211,32,mat.slate,'Medium','r',200)
            im=widescreen('1120-sea-walk',12+sec*60+sample)
            crop=(x+20,244,838,471.375)
            c.save()
            c.clipRRect(sk.RRect.MakeRectXY(R(*crop),16,16),True)
            pic(c,im,*crop)
            c.restore()
            # The gaps between marks correspond to the time an image stays on screen.
            start=x+42; length=793; y=762
            line(c,(start,y),(start+length,y),0xffdce7ed,7)
            line(c,(start,y),(start+length*now/60,y),hue,6)
            for k,n in enumerate(times):
                px=start+length*n/60
                dot(c,px,y,12 if idx==k else 8,hue if k<=idx else 0xffb3c9d0,white,2)
            bar=start+length*now/60
            line(c,(bar,y-20),(bar,y+20),mat.deep,4)
            tx(c,'第 '+str(sec+1)+' 秒',x+35,816,27,mat.slate,'Medium')
            tx(c,'画面 '+str(idx+1)+' / 6',x+845,816,28,hue,'Bold','r',250)
            c.restore()
        c.restore()
    if exit>0:
        u=max(0,age-.10)
        group(c,exit,0,29,anchor=(960,490),scale=.022)
        window=Window('stills/shot-10-04.png',(492,135,1380,588),lens=(458,106,1444,646))
        _real(c,window,u,_PANEL,left=span-age)
        x=1224; y=161
        mat.card(c,x,y,620,672,28,white,1.,1.1)
        _label(c,u,'同一段转身',1534,224,518,mat.deep,.02,44)
        _label(c,u,'先试一项，再走一次原路',1534,286,540,_GREEN,.21,33)
        # Continue at normal speed from a different take, never label it a benchmark.
        from reel_room import dissolve,reel
        label='factory-transmission'
        footage=dissolve(label,(3+u)*reel(label).fps)
        r=(1246,326,576,324)
        c.save()
        c.clipRRect(sk.RRect.MakeRectXY(R(*r),17,17),True)
        pic(c,footage,*r)
        c.restore()
        _label(c,u,'转头时还会突然停住吗？',1534,713,552,mat.deep,.67,35)
        _label(c,u,'沿路建筑有没有晚一点才出现？',1534,775,557,_BLUE,.96,30)
        c.restore()
    mat.head(c,i,i.heading,('同一路段 · 三倍慢放','把工作分到不同帧')[j],i.role,'帧间隔示意',t,0,fr/i.frames)

def _backpack(pl,c,fr):
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    mat.bed(c,i.ch,t)
    if j:
        w=Window('stills/shot-09-03.png',(526,831,548,67),
              aperture=(60,424,1540,476),lens=(357,510,918,390))
        hint='按数字键 1 到 9 切换物品'
        _real(c,w,age,left=span-age)
        tag='安卓实拍'
    elif age<3.02:
        w=Window('stills/shot-09-03.png',(1099,792,98,106),
              aperture=(0,130,1600,770),lens=(686,566,798,334))
        _real(c,w,age,left=3.02-age)
        hint='E 打开或收起物品栏'
        tag='安卓实拍'
    else:
        w=Window(_CURRENT+'backpack.png',(297,49,116,28),lens=(247,27,595,436))
        _real(c,w,age-3.02,_PANEL,left=span-age)
        hint='背包和语音各有一个键'
        tag='3.5.1 实拍'
        _guide(c,i,age-3.02,'默认按键 · 改过的以实际为准','别把这三个键混用',
           (('E　物品栏','查看自己携带的东西'),
            ('X　机械动力背包','图里打开的是安山背包'),
            ('V　语音菜单','后面用它设置按键通话')),
           1+glide((age-5.14)/.44))
    mat.head(c,i,i.heading,hint,i.role,tag,t,0,fr/i.frames)

def _mobile_focus(pl,c,fr):
    """Pan over one clean aperture, so moving targets and their outlines agree."""
    i=pl.i
    t=fr/60
    j,age,span=cinema.where(i,fr)
    idx=pl.k
    d=pl.f
    mat.bed(c,i.ch,t)
    tags={
        (6,14):('当前实例的齿轮','全局设置的位置'),
        (6,28):('左下角的整合包版本','下一步区分触控方式'),
        (6,29):('先移动箭头','再轻点屏幕上的左键','直接触摸模式点按钮'),
        (9,3):('按住圆盘向上推','拖动空白处转头'),
        (10,11):('主菜单右下角的入口','在视频设置里选择预设'),
        (10,12):('切换画面预设','按需进入自选优化','这里只控制快捷入口'),
        (10,13):('前两行是常规画面与光影','远景和地图单独调整','点应用保存'),
    }
    mode='安卓实拍'
    x,y,w,h=0,108,1600,792
    rects=d.focus
    stops=d.ticks
    lenses=[None]*len(rects)
    if idx==(6,14):
        y,h=0,900
        rects=(d.focus[0],(1502,6,65,48))
        stops=tuple(a/60 for a in i.local)
        lenses=((825,487,775,408),(789,0,811,345))
    elif idx==(6,28):
        lenses=((0,539,884,356),)
    elif idx==(6,29):
        y,h=357,543
        lenses=((0,365,862,352),(741,357,845,357),(0,365,862,352))
        mode='触控方式对照'
    elif idx==(9,3):
        lenses=((0,277,920,519),(396,145,902,436))
        mode='手势示意'
    elif idx==(10,11):
        lenses=((777,542,820,356),)
    elif idx in {(10,12),(10,13)}:
        y,h=112,648
        lenses=cinema.MOBILE_VIEWS[idx][1:]
    at=max(k for k,start in enumerate(stops[:-1]) if t>=start)
    now=t-stops[at]
    remain=stops[at+1]-t
    rect=rects[at]
    zone=cinema.S
    def pose(k):
        if k<0:return cinema.aspect(w,h,zone)
        z=rects[k]
        focus=(z[0]-x,z[1]-y,*z[2:])
        assert cinema.inside(focus,(0,0,w,h),m=0)
        lens=lenses[k]
        region=(lens[0]-x,lens[1]-y,*lens[2:]) if lens else None
        return cinema.camera(w,h,focus,region,zone,cap=3.12)
    before=pose(at-1)
    after=pose(at)
    progress=glide((now-(.31 if not at else .06))/(1.39 if not at else .95))
    p=cinema.blendpose(before,after,progress)
    px,py,pw,ph=cinema.visible(p,w,h,zone)
    scale,ox,oy=p
    mat.card(c,px-4,py-4,pw+8,ph+8,24,white,1.,1.14)
    c.save()
    try:
        c.clipRRect(sk.RRect.MakeRectXY(R(px,py,pw,ph),19,19),True)
        pic(c,loadpic(d.file),ox,oy,w*scale,h*scale,src=(x,y,w,h))
    finally:c.restore()
    window=(scale,ox-x*scale,oy-y*scale)
    ring=cinema.place(window,rect)
    a=now-(.81 if not at else .38)
    alpha1=arrive(a,0,.31)*glide(remain/.26)
    if alpha1 and cinema.inside(ring,zone):
        cinema.atom(c,*ring,a,alpha1,_GREEN)
    if idx==(9,3):
        # A labelled swipe, not a simulated game response.
        move=glide((now-2.14)/1.57)
        opacity=arrive(now,1.7,.37)*glide((5.1-now)/.6)
        rx,ry,rw,rh=ring
        origin=(rx+rw*(.5 if not at else .19),ry+rh*(.52 if not at else .62))
        target=(origin[0]+(rw*.6 if at else 0),origin[1]-rh*(.3 if not at else .16))
        if opacity>0:
            line(c,origin,target,alpha(white,opacity),9,move)
            line(c,origin,target,alpha(_GREEN,opacity),4,move)
            dot(c,mix(origin[0],target[0],move),mix(origin[1],target[1],move),18,
                alpha(_GREEN,opacity),alpha(white,opacity),4)
    hints=tags[idx]
    hint=hints[j if len(rects)==1 else at]
    mat.head(c,i,i.heading,hint,i.role,mode,t,0,fr/i.frames)

def _keyboard(pl,c,fr):
    # The original menu crop superimposed the game logo on Esc. Use the same
    # physical layout in the practice world, showing the lower key row only.
    import sequences as seq
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    pos=0 if pl.k==(8,8) else j
    rect=((211,111,104,78),(365,111,127,78))[pos]
    mat.bed(c,i.ch,t)
    _real(c,Window('stills/shot-09-03.png',rect,(0,102,672,218),
                    (142,104,402,118)),age,seq.LEFT,left=span-age)
    if pl.k==(8,8):
        seq.layout_note(c,i,age,seq.ANNOTATIONS[pl.k][j],span)
    else:
        _guide(c,i,t,'安卓 · 当前布局示例','先后要点两个键',
              (('先点 T','让游戏打开聊天输入栏'),
               ('再点「输入法」','调出手机自己的键盘'),
               ('确认在游戏内','密码指令不要发进群聊')),
              0 if not j else 1+glide((age-4.)/.56))
    mat.head(c,i,i.heading,i.keys[j],i.role,'安卓实拍',t,0,fr/i.frames)

def _copy(pl,c,fr):
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    mat.bed(c,i.ch,t)
    d=pl.f
    _real(c,Window(d.file,d.focus[0],lens=(301,692,821,336)),t,_PANEL,
          left=(i.frames-fr)/60)
    _guide(c,i,t,'绑定指令 · 先看设备','接下来在哪里发',
           (('同一台电脑','切到聊天软件，按 Ctrl + V'),
            ('同一台手机','切到聊天软件，长按输入框粘贴'),
            ('电脑玩、手机发','两边通常不互通，请照着输入')),
            glide((t-3.72)/.57)+glide((t-i.local[1]/60)/.54))
    mat.head(c,i,i.heading,i.keys[j],i.role,'操作对照',t,0,fr/i.frames)

def _heap(pl,c,fr):
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    mat.bed(c,i.ch,t)
    _real(c,Window('surround/mobile-memfinal.png',(1246,614,119,56),
                   lens=(500,421,1100,363)),t,_PANEL,left=(i.frames-fr)/60)
    if not j:
        _guide(c,i,age,'日志里可能出现的字样','先看它写了什么',
          (('Java heap space','游戏申请的堆空间不够了'),
           ('-Xmx2048M','例如上限约为 2 GB'),
           ('对照启动器设置','左图是另一份 4096 MB 示例')),
          glide((age-2.4)/.54)+glide((age-4.56)/.52),_AMBER)
    else:
        _guide(c,i,age,'保留原来的内存值','什么时候需要调整',
          (('先查是不是同一份游戏','在启动器核对实例和版本'),
           ('有余量再手动调','记下原值，调整步骤见 06'),
           ('重启后看新日志','仍有错误，请按 13 反馈')),
          glide((age-2.32)/.46)+glide((age-4.81)/.52))
    mat.head(c,i,i.heading,i.keys[j],i.role,'读日志示例',t,0,fr/i.frames)

_SCREENS={(6,14),(6,28),(6,29),(9,3),(10,11),(10,12),(10,13)}
_CUSTOM=_SCREENS|{(7,4),(7,5),(7,6),(8,2),(8,8),(8,9),(9,4),(9,9),(9,11),(9,12),
                  (10,2),(10,4),(10,16),(12,12),(12,13),(12,14)}

def _dispatch(pl,c,fr):
    k=pl.k
    j,age,span=cinema.where(pl.i,fr)
    if k in _SCREENS:
        _mobile_focus(pl,c,fr)
    elif k==(7,4):
        _single(pl,c,fr,Window(_CURRENT+'title.png',(89,417,208,40),
                lens=(15,316,647,322)),'3.5.1 实拍','多人游戏入口',continuous=True)
    elif k==(7,5):
        if not j:
            _single(pl,c,fr,Window(_CURRENT+'routes.png',(100,313,66,240),
                            lens=(6,278,820,330)),'线路列表','不同地名进入同一个世界')
        else:
            _single(pl,c,fr,Window('stills/shot-07-05.png',(905,505,152,287),
                    (96,439,1077,385), (90,450,1020,350)),'实测示例','先比较右边的毫秒数')
    elif k==(7,6):
        if not j:
            _single(pl,c,fr,Window('stills/shot-07-06.png',(134,502,904,57),
                           (64,385,1441,267),(80,386,1180,262)),'安卓实拍','选中的线路会高亮')
        else:
            _single(pl,c,fr,Window(_CURRENT+'routes.png',(78,562,170,42),
                           lens=(19,437,654,267)),'按钮位置','未选时按钮为灰色')
    elif k==(8,2):
        _copy(pl,c,fr)
    elif k==(8,9) or (k==(8,8) and j==1):
        _keyboard(pl,c,fr)
    elif k==(9,4):
        _backpack(pl,c,fr)
    elif k==(9,9):
        _controls(pl,c,fr)
    elif k==(9,11) and j==3:
        _voice(pl,c,fr,Window(_VOICE+'practice-talkkeys.png',(447,665,865,68),
                              (351,474,1249,419),(365,514,1161,279)))
    elif k==(9,12) and j==1:
        _voice(pl,c,fr,Window(_VOICE+'practice-voicekeys.png',(443,362,866,109),
                              (335,279,1212,198),(387,318,1010,157)))
    elif k in {(10,2),(10,16)}:
        _map_grid(pl,c,fr)
    elif k==(10,4):
        _frames(pl,c,fr)
    elif k==(12,12) and j==1:
        _voice(pl,c,fr,Window('stills/shot-06-28.png',(2,775,525,121),
                           (0,142,1600,758),(0,530,920,369)))
    elif k==(12,13):
        _heap(pl,c,fr)
    elif k==(12,14) and j==1:
        _voice(pl,c,fr,Window('stills/shot-10-12.png',(483,167,1075,50),
                            (0,110,1600,630),(395,112,1200,452)))
    else:return False
    return True

def draw(pl,b,c,fr):
    if getattr(pl.i,'episode','') not in EDITS:return False
    if pl.k not in _CUSTOM:return False
    from director import subtitle
    c.save()
    try:
        if not _dispatch(pl,c,fr):return False
    finally:c.restore()
    subtitle(c,pl.i,fr,False)
    return True
