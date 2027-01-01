"""13 and 13A. Follow the failing instance all the way to a dated file.

The only screenshot overlays are privacy masks and camera focus marks. The
walk, summary, timed samples and file list are from the same tutorial run.
No login data, original logs or machine-specific file paths are build inputs.
"""
from route_motion import (white,DEEP,SEA,BAY,ALERT,OCEAN,FOG,ss,soft,mix,
                          centered,box,line,alpha,rc,pic,tx,loadpic,dot,sk)
from follow_real import arrival,lens
from log_cards import VIEW,closed,panel
from log_walk import camera,HINTS
from return_guide import _companion
from return_guide_reels import filename
from review_script import edit
from director import subtitle
from cinema import where
import folio as mat

LOG={
 1:edit('先留下出错的现场',
        '拍下完整提示，记下刚才的操作和时间。先别重开，新的日志可能盖掉这一次。',
        '电脑用 PCL，点左下「版本选择」，等列表加载完。找到出错的那份游戏。安卓闪退可以直接看安卓分支。'),
 2:edit('从这份游戏找到文件夹',
        '选中那一行，回到首页。只查文件，不用点「启动游戏」。点它右下方的「版本设置」。',
        '在「快捷方式」里找「版本文件夹」。游戏运行时会把过程写进这里的 logs，下面按出错阶段分开找。'),
 3:edit('下载时哪个文件先失败',
        '还没下载完，先看失败的任务。记下下载线路、第一个失败的文件名和报错原文。',
        '按官网帮助里的反馈模板填写。网址里可能带有临时通行码，公开求助先只写文件名和错误。'),
 4:edit('PCL 有导出按钮时',
        '看到这个窗口，先点右下角「导出错误报告」，存在自己找得到的地方，记下文件名。',
        '注意这里写着「不能完全确定」。先别删它提到的模组。报告先留在本机，检查过副本再分享。'),
 5:edit('没有导出按钮时',
        '还没进游戏就出了错，找放启动器的文件夹。这个便携版里有个 PCL 文件夹，双击打开。',
        '选 Log1.txt。有时只显示 Log1，类型是「文本文档」。先复制一份，原件留在原处。'),
 7:edit('安卓闪退后先保存日志',
        '在 Zalith 报错窗口找「分享日志」。系统让你选应用时，优先选能保存到本机的方式。',
        '如果只能直接发给别人，先取消。回到启动器，从出错的游戏找日志。别把原件直接发到大群。'),
 8:edit('安卓没有弹窗也能找',
        '在实例旁点齿轮，打开「版本概览」。先看「运行日志」。像图里这样是灰色的，就换个入口。',
        '点「版本文件夹」找 latest_game.log。再记手机型号、安卓版本和渲染设置。'),
 9:edit('进过游戏，打开 logs',
        '电脑接着看刚才的版本文件夹。这里换用练习目录。双击 logs，看地址栏最右边多了一层。',
        '只看到 latest，就点「查看」，勾「文件扩展名」。现在看见 latest.log 了。文件本身没变。'),
 10:edit('看日期，别拿错日志',
         '顺着 latest.log 这行看修改日期。时间对得上才复制。对不上，先确认游戏选对了没有，后来是否又启动过。',
         '回上一级。游戏崩溃时，找同一次的 crash-reports 报告。还有一种文件以 hs_err_pid 开头，数字会不同。'),
 11:edit('提示里也能找到保存位置',
         '日志里有 SIGSEGV 等字样时，可能另有 Java 错误报告。电脑按 Ctrl 加 F，搜 An error report。',
         '看下一行的保存位置。安卓从「版本文件夹」找。没有那份文件就先留启动器日志，别改手机权限。'),
 12:edit('自动更新没有完成',
         '拍下游戏主菜单版本、失败提示和自动更新开关。回到这份游戏的文件夹，找 .motiquies-update。',
         '先别删这里的文件。保留这次的 events.log 和错误时间。没有就照实说，不用新建，也不用重装。'),
 13:edit('断线、地图和远景问题',
         '断线时留完整提示和线路。地图问题再记下下载范围、地表还是洞穴、是否暂停过同步。',
         '远景显示异常，就在同一地点、同一视角拍两张图。一次只改一个开关，再记下光影名称和版本。'),
 22:edit('只处理准备分享的副本',
         '原件留在本机。另存副本，遮住账号、密码、令牌、验证码、邮箱、个人路径、服务器地址和私人坐标。',
         '再打开副本核对一次，保留时间、版本和错误。压缩包里也可能有隐私，拿不准就只描述现象。'),
 23:edit('别人怎样能重现这个问题',
         '例如，昨晚九点四十点了启动游戏，红色进度条走到一半窗口就消失。再写上系统、启动器和游戏版本。',
         '只把检查过的副本交给负责处理的人。解决后补充哪一步管用。确认用不上，再清掉多导出的副本。')
}
BENCH={
 14:edit('看转头，也看方块反应',
         '先看路边的树。转头时整幅画面一顿一顿，可以做一次画面记录。先记下地点和刚才的动作。',
         '如果画面很顺，放好的方块却又消失，还要查网络和服务器。几个人同时遇到，记下时间和线路。'),
 15:edit('回到平时会卡的地方',
         '先保持平时的画质和帧率上限。按 Esc，在暂停菜单左上角点「性能诊断」。',
         '点上面的「联合记录」。它会一起记下每帧耗时和游戏在忙什么。选了这一项，就跳过后面的手动命令。'),
 16:edit('重走那段会卡的路',
         '等三秒预热，照常走动和转头。记下在哪儿顿了一下。最多记六十秒有效画面，别切出去或打开菜单。',
         '等候过程略过。先有帧率摘要，再等「联合报告已生成」。记住最后这个压缩包的文件名。'),
 17:edit('把这次的报告找出来',
         '回到这份游戏的文件夹。和 mods 在同一层的 motiquies-bench 存着你的记录。双击打开。',
         '对照刚才的文件名和修改时间。几行名字很像，看「类型」列，找压缩文件夹。先别直接发送。',
         '没找到压缩包，就先留同一次的文本和表格。另有采样时，再到 config 里面的 spark 按时间找。'),
 18:edit('平均帧率为什么看不出这一顿',
         '比如平均接近 59 帧，走路却会卡一下。看第 3 秒的高柱子，有一帧等了近四分之一秒。',
         '低帧看的是最慢的那批画面。把当时的动作和报告放在一起。做对照时走同一路线，画质和帧率上限别变。'),
 19:edit('另一种办法，单独记录 spark',
         '只有需要单独采样才走这条路。按 T，输入下方完整命令。注意 sparkc 最后有个 c。',
         '按回车，看到黄色的 running，说明已经开始。照常操作约三十秒，记下最卡的时刻。结束还要手动保存。'),
 20:edit('保留手动采样',
         '要留这次结果，按 T，输入下面的停止命令。保留两个短横线和 save-to-file，再按回车。',
         '看到 save complete 才是保存完成。打开游戏目录的 config，再进 spark，按修改时间找同一次的文件。'),
 21:edit('另一种结果，放弃这次采样',
         '这条和保存二选一。手动采样仍在进行，确定不要结果时，才输入下方的 cancel 命令。',
         '看到 cancelled 表示已取消。后面若还有红字，保留完整提示和日志，别把它当成保存成功。'),
 38:edit('用一句话说清哪一刻卡住了',
         '例如，在这条街上直走，开始记录约三秒后顿了一下。再说当时的分辨率、帧率上限和光影开关。',
         '给处理问题的人看同一次的记录，先核对隐私。确认收到、不再需要对照后，只清理多导出的副本。')
}
def install():
    from review_script import SHOTS
    for episode,items in (('13',LOG),('13A',BENCH)):
        SHOTS.setdefault(episode,{}).update({(11 if k==38 else 13,k):v for k,v in items.items()})

def _read(pl,name,t):
    v=pl.vid(filename(name))
    return v(round(v.fps*t))

def _label(c,i,text,t):
    y=22-6*(1-soft(t,0,.42))
    mat.card(c,54,y,1811,89,24,white,1,.93)
    tx(c,i.episode,85,y+60,42,BAY,'Bold','l',115)
    line(c,(217,y+22),(217,y+69),0xffb9d8e1,3)
    tx(c,'查日志' if i.episode=='13' else '查卡顿',243,y+59,37,OCEAN,'Medium')
    tx(c,i.heading,417,y+60,42,DEEP,'Bold','l',610)
    # The compositor can put music credits in the right-hand strip.
    tx(c,text,1310,y+59,33,SEA,'Medium','r',min(491,852-min(610,len(i.heading)*42)))

def _photo(name):
    if name.startswith(('field-','real-')):name='../../windows/'+name
    elif name in ('switches','offline-map'):name='../../MC-demo/screenshots/'+name
    else:name='stills/'+name
    return loadpic(name+'.png')

def _screen(c,im,pose,t,marks=(),area=None,masks=(),slot=VIEW,edge=0):
    """Move one camera over the source. Occlusion happens *after* every camera
    transform and before annotations, with no blur or simulated click."""
    x,y,w,h=slot
    c.save()
    try:
        rc(c,x,y,w,h,17)
        if edge:
            slot=(x+edge,y+edge*h/w,w-2*edge,h*(1-2*edge/w))
        remap=lens(c,im,pose,slot,area)
        for rect in masks:
            mx,my,mw,mh=remap(*rect)
            box(c,mx-2,my-2,mw+4,mh+4,3,0xff45646c)
            if mx+mw*.32>VIEW[0] and my>=VIEW[1]:
                centered(c,'已遮挡路径',mx+mw*.5,my+mh*.46,min(28,.69*mh),white,'Medium',.87*mw)
        for a,z,rect,*color in marks:
            if a<=t<=z:
                closed(c,remap(*rect),t,a,z,color[0] if color else SEA)
    finally:
        c.restore()

def _still(c,name,age,poses,marks,area=None,masks=(),slot=VIEW,edge=0):
    _screen(c,_photo(name),arrival(poses,age),age,marks,area,masks,slot,edge)

def _same_card(c,t,j,entry):
    _companion(c,entry,j,2,t,t,1)

def _walk(pl,c,t,idx):
    # The cut between old account edits (which are irrelevant and private)
    # is under a locked crop of the lower part of the same PCL button.
    if idx in (1,2):
        if idx==1 and t<5.55:
            _still(c,'field-preview-note',t,
                   ((0,412,221,756),(1.36,300,182,512),(3.1,300,182,512),(4.9,314,246,538)),
                   ((.64,2.96,(87,128,252,27)),(3.3,5.5,(84,250,326,72),BAY)))
            panel(c,0,0,t,t,t/17.15,'拍下提示，记住发生时间')
            return '记录示例'
        if idx==1:
            s=t-5.55
            name,a=('rchoose',s) if s<11 else ('rplayer',s-11)
            phase=1 if s<5.60 else 2
            panel(c,0,phase,s-(0 if phase==1 else 5.60),t,t/17.15,
                  '列表还空着就稍等' if phase==1 else '演示是旧版实例名')
        else:
            name='rplayer'
            a=arrival(((0,.60),(4,4.60),(6.65,7.25)),t,False)[0] if t<=6.65 else arrival(
              ((6.65,20.28),(9.45,23.08),(14,26.85),(19.55,28.78)),t,False)[0]
            phase=0 if t<4.1 else 2 if t<6.8 else 3 if t<10 else 4
            panel(c,1,phase,t-(0,0,4.1,6.8,10)[phase],t,t/19.55,
                  ('选中当时出错的游戏','','实际版本看游戏主菜单','这里暂时不用进游戏','下一段换用练习目录')[phase])
        if name=='rchoose' and a<4.84:
            # No PCL account is in this shot, only the lower launch controls.
            ck=arrival(((0,765,659,485),(1.4,727,653,432),(4.72,725,673,423)),a)
            area=(531,560,858,203)
            masks=()
        elif (name=='rchoose' or a<=4.76):
            ck=arrival(((4.85,1086,415,538),(6.6,1083,396,493),(10.94,1083,398,493)),a if name=='rchoose' else 10.94)
            area=(830,265,558,495)
            masks=()
        else:
            # Privacy-safe crop stays below the account selector. No click or
            # account information is reconstructed during the omitted typing.
            ck=arrival(((4.76,715,651,380),(6.1,700,663,357),(20.65,700,663,357),
                        (22.8,703,668,351),(23.16,761,652,406),(25.5,917,622,454),
                        (28.77,868,644,403)),a)
            area=(531,562,858,203) if a<23.44 else (536,370,842,386)
            masks=()
        marks=[]
        for lo,hi,r in HINTS[name]:
            if r[0]==864:r=(862,373,258,42)
            if r[0]==716:r=(715,641,142,38)
            marks.append((lo,hi,r))
        _screen(c,_read(pl,name,a),ck,a,marks,area,masks)
        return 'PCL 实拍 · 旧实例名'
    a=t if idx==9 else t+19.75
    if a<=28.97:
        hints=HINTS['rclogsall']
        seek=camera('rclogsall',a)
        # Limit the recorded Explorer to this instance and its file list.
        area=(0,0,980,592)
        # Explorer's View ribbon fully covers the address in frames 303–416.
        # Do not place the privacy label on top of the ribbon buttons.
        privacy=() if 303<=round(a*30)<=416 else ((107,50,305,30),)
        _screen(c,_read(pl,'rclogsall',a),seek,a,hints,area,privacy)
        seq=[(0,2,0,'位置可能和你的不同'),(2,2,1,'这一层存放游戏日志'),
             (8.33,3,0,'若已看到 .log 就跳过'),(11.7,3,1,'Windows 11 用「查看 → 显示」'),
             (15.08,3,2,'不要手动重命名'),(18.74,4,0,'对照出错那一次的时间'),
             (24.92,5,0,'还要查崩溃文件时再返回')]
        beg,k,m,msg=next(v for v in reversed(seq) if a>=v[0])
        panel(c,k,m,a-beg,t,t/(19.75 if idx==9 else 17.7),msg)
        return '练习目录实拍'
    _still(c,'field-marked',a-28.97,
           ((0,517,452,774),(2.23,481,399,502),(5.24,494,549,510),(7.94,474,593,385)),
           ((.45,2.1,(302,350,69,20)),(2.32,4.4,(300,371,80,24)),(5.0,8.5,(299,601,134,26),BAY)))
    _same_card(c,t,1,('崩溃时','回到游戏目录','和 mods 同一层','这里演示文件名格式','hs_err_pid…log','没有就先留现有日志'))
    return '文件名示例'


# File photographs remain complete, proportionally fitted, even for short
# dialog-only source images. The white margin is the lesson's paper.
def _strip(c,name,age,marks,poses):
    im=_photo(name)
    w,h=im.width(),im.height()
    height=1216*h/w
    box(c,*VIEW,17,mat.pair(BAY,white,.945))
    left,top=95,506-height/2
    _screen(c,im,arrival(poses,age),age,marks,slot=(left,top,1216,height))

def _logs(pl,c,k,t,j,u):
    if k in (1,2,9,10):
        return _walk(pl,c,t,k)
    if k==3:
        if not j:
            _still(c,'shot-13-03',u,
                   ((0,979,548,1818),(2.7,674,546,1115),(7.5,671,547,941)),
                   ((.3,2.54,(332,441,275,78)),(2.93,7.96,(343,521,869,88),BAY)),(80,190,1961,887))
        else:
            _still(c,'report-template',u,
                   ((0,796,520,1570),(3.1,594,465,926),(6.3,625,800,1000)),
                   ((1.42,3.96,(190,334,437,83)),(4.88,8.66,(189,825,379,44),BAY)))
        steps=(('下载失败','看第一条错误','哪份文件没下完','记下下载线路和原文','还没启动过','不一定有游戏日志'),
               ('!反馈模板','缺的填「未知」','尽量给出文件名','长链接先留在自己手中','隐私检查','不公开带凭据的网址'))
        source='官网截图示例'
    elif k==4:
        _strip(c,'raw-13-04',t,
               ((.79,7.98,(660,181,104,31)),(8.52,14.92,(606,70,146,23),ALERT)),
               ((0,397,118,795),(2.38,397,118,795),(4.1,623,157,545),
                (7.66,623,157,545),(9.63,569,85,607),(13.2,569,85,607),(15.25,397,118,795)))
        steps=(('电脑启动失败','导出错误报告','右下角的按钮','报告只保存在本机','没有这个按钮','再看下一种做法'),
               ('!先保留原样','模组名是线索','还不能确定原因','先别删除或禁用模组','导出的报告','不要把原件发进群'))
        source='PCL 报错截图'
    elif k==5:
        if not j:
            _still(c,'real-open',u,
                   ((0,529,385,814),(2.49,493,353,547),(6.37,466,308,409)),
                   ((.28,2.42,(338,310,226,48),BAY),(2.91,7.53,(330,267,59,22))),
                   (123,192,843,496))
        else:
            _still(c,'real-logs-open',u,
                   ((0,552,292,742),(2.25,508,241,427),(4.68,577,241,587),(6.5,595,241,587)),
                   ((.2,1.84,(552,160,49,25)),(2.1,4.25,(331,224,56,22)),
                    (4.54,6.69,(729,223,74,25),BAY)),(128,126,839,585))
        steps=(('启动器自己的记录','先找 PCL 文件夹','和启动器放在一起','游戏可能还没来得及写日志','不用再开一次游戏','只找这一次的记录'),
               ('复制一份','Log1.txt','对照日期和类型','Log1 也可能是同一份','复制后再粘贴','Ctrl + C    →    Ctrl + V'))
        source='便携版目录截图'
    elif k==7:
        _still(c,'raw-13-07',t,
               ((0,960,540,1920),(2,960,540,1920),(4.7,1457,731,938),
                (9.5,1457,731,938),(12.7,1533,789,812),(15.92,960,540,1920)),
               ((.27,1.99,(41,84,351,61),BAY),(2.87,10.88,(1339,791,555,75)),
                (11.36,14.6,(1339,701,555,73),ALERT)))
        steps=(('安卓崩溃','选「分享日志」','从上往下第二个','先找能保存到本机的方式','如果能保存','记住保存的位置'),
               ('!检查内容以前','别发分享链接','可先取消分享','从启动器找日志文件','没有这个弹窗','看下一个入口'))
        source='Zalith 截图'
    elif k==8:
        _strip(c,'shot-13-08',t,
               ((.56,3,(36,30,135,34),BAY),(3.13,9.32,(607,85,151,59),ALERT),
                (10,16.88,(38,246,179,59))),
               ((0,650,201,1300),(3.1,650,201,1300),(5.81,715,146,811),
                (8.33,715,146,811),(10.6,522,205,1044),(13.2,465,241,930),(16.5,425,262,820)))
        steps=(('版本概览','运行日志','这一项是灰色','先确认是出错的那份游戏','如果能打开','先把这次日志保存在本机'),
               ('安卓版本文件夹','latest_game.log','这是启动器的记录','文件没找到也照实写','还要补充','渲染器名称和 SFPEW 开关'))
        source='Zalith 截图'
    elif k==11:
        if not j:
            _still(c,'field-hs',u,
                   ((0,456,277,807),(2.67,411,257,565),(5.8,399,260,531),(8.95,391,291,501)),
                   ((.51,2.68,(133,220,549,31),BAY),(3.01,6.19,(156,263,80,25),ALERT),
                    (6.47,9.24,(155,303,149,27))))
        else:
            _still(c,'field-look',u,
                   ((0,499,258,755),(2.57,440,267,609),(5.34,395,285,499),(8.9,392,283,484)),
                   ((.4,4.28,(161,248,447,23)),(4.42,9.06,(161,271,354,24),BAY)))
        steps=(('Java 崩溃时','搜关键字','An error report','在当次启动器日志里查找','电脑查找文字','按住 Ctrl 再按 F'),
               ('下一行','看你自己的路径','hs_err_pid…log','图中的数字只用来举例','找不到文件','先留现有日志和报错'))
        source='已脱敏的示例'
    elif k==12:
        a=arrival(((0,.25),(8.87,4.12),(11,5.75),(19,11.89)),t,False)[0]
        pose=arrival(((0,468,265,936),(2.93,331,192,596),(6.69,297,217,443),
                      (9.78,401,173,742),(12.7,502,166,612),(15.71,263,165,474)),t)
        _screen(c,_read(pl,'rcupfolder',a),pose,t,
                ((1.87,8.84,(176,157,140,24)),(10.09,13.72,(557,51,153,30),BAY),
                 (14.3,18.96,(174,111,96,44),BAY)),(0,0,983,616),((107,50,305,30),))
        steps=(('自动更新','看游戏主菜单','再查更新开关','启动器的旧名字可能不变','找以点开头的目录','.motiquies-update'),
               ('!只读查看','有几份就留几份','不重置，不删文件','示例里只有 current 和 lock','失败后怎么办','10A 看重试和错误提示'))
        source='练习目录实拍'
    elif k==13:
        if not j:
            _still(c,'offline-map',u,
                   ((0,960,540,1920),(2.65,913,397,1237),(6.04,840,554,1051)),
                   ((.62,2.66,(417,244,439,50)),(2.92,5.63,(416,427,405,54),BAY),
                    (5.89,8.49,(417,703,535,59),BAY)))
        else:
            _still(c,'switches',u,
                   ((0,960,540,1920),(2.53,490,755,934),(4.76,876,445,1493),
                    (6.98,1177,359,1462)),
                   ((.64,3.54,(59,824,255,56),BAY),(5.21,8.27,(500,182,1361,62))))
        steps=(('地图没有更新','范围和图层','线路有没有切换','这里只是设置位置示例','实际断线','完整保存断开提示'),
               ('看远景变化','固定位置和视角','每次只改一个开关','记录开关原来的状态','同一位置两张图','改动前和改动后'))
        source='游戏设置截图'
    elif k==22:
        _still(c,'field-share',t,
               ((0,386,217,725),(2.87,316,176,526),(6.2,294,184,496),
                (9.91,342,215,592),(13.68,321,239,530),(17.7,343,216,613)),
               ((.59,2.53,(56,96,244,31),BAY),(2.91,8.93,(58,143,257,72),ALERT),
                (9.42,13.25,(60,224,323,28)),(13.63,17.92,(60,252,328,26),BAY)))
        steps=(('!先改副本','遮住私人信息','只遮一张图还不够','压缩包里可能也有原始文件','别发整个游戏','不发账号文件或存档'),
               ('发前再打开','还能看清哪里错吗','时间和错误要留下','没把握就先用文字说明','得到回复再行动','只给必要的脱敏资料'))
        source='已脱敏的示例'
    elif k==23:
        if not j:
            _still(c,'field-preview-note',u,
                   ((0,433,239,749),(2.45,352,167,562),(5.5,321,238,504),(8.73,364,241,586)),
                   ((.64,2.76,(84,127,282,31)),(3.01,5.16,(82,167,228,73),BAY),
                    (5.37,8.71,(84,251,343,72))))
        else:
            _still(c,'report-template',u,
                   ((0,700,692,1239),(3.67,544,741,954),(6.1,655,1099,1164),(8.62,703,1178,1264)),
                   ((.45,2.53,(188,747,257,82)),(2.83,4.53,(180,859,286,65),BAY),
                    (5.91,8.68,(140,1193,553,105))))
        steps=(('发给处理问题的人','哪天，做了什么','结果和预期差在哪','再写已经试过的办法','卡的是画面','13A 记录一次走动'),
               ('处理完再收尾','补充解决办法','方便后来的人查找','还需对照的文件先留着','只清多导出的副本','别误删还在用的游戏'))
        source='反馈示例' if not j else '官网截图示例'
    else:
        raise AssertionError(k)
    _companion(c,steps[j],j,len(steps),t,u,1)
    return source

# Quarter-second bins from the same joint recording as the source take. Each
# column is max(frame_ns) / 1e6 for 250000*i < end_us <= 250000*(i+1).
# Only the 20 anonymous values are shipped; captures and raw profiles stay local.
PEAK=(27.46,28.47,27.65,27.82,27.47,28.15,27.21,30.84,29.48,30.96,
      28.98,53.86,32.02,246.43,29.88,30.04,28.15,27.75,28.47,28.78)
# The corresponding frame finished at 3.350417 (246.4322 ms, moving=1).
# Capture clocks: lessonWalk frames 929 and 930 straddle 38.807714–39.066240.
# Sync is approximate; absolute clocks, coordinate HUD and map are omitted.
CLIP_ZERO=35.716
STREET=(168,145,1408,623)
def _road(c,pl,sec,slot):
    im=_read(pl,'rlessonWalk',sec)
    x,y,w,h=slot
    c.save()
    try:
        rc(c,x,y,w,h,17)
        lens(c,im,(903,459,1408),slot,STREET)
    finally:
        c.restore()

def _voxel(c,x,y,w,h,col):
    # Simple solid columns, not imitations of Minecraft blocks.
    if h<.04:return
    s=min(7,h*.43)
    box(c,x,y-h,w,h,2,col)
    box(c,x,y-h,w,s,1,mat.pair(col,white,.28))
    box(c,x+w-5,y-h+2,5,h-2,1,mat.pair(col,DEEP,.23))

def _block(c,x,y,s,tint,p):
    if p<.001:return
    # Geometric, original server-response diagram, no scripted game interaction.
    y+=18*(1-p)
    for group,col in (
      (((-1,-.47),(0,-.97),(1,-.47),(0,.03)),mat.pair(tint,white,.24)),
      (((-1,-.47),(0,.03),(0,1),(-1,.50)),tint),
      (((1,-.47),(0,.03),(0,1),(1,.5)),mat.pair(tint,DEEP,.29))):
        path=sk.Path()
        for m,(a,b) in enumerate(group):
            (path.lineTo if m else path.moveTo)(x+s*a,y+s*b)
        path.close()
        c.drawPath(path,sk.Paint(AntiAlias=True,Color=alpha(col,p)))

def _response(pl,c,t):
    p=ss(t,9.55,1.03)
    _road(c,pl,min(11.4,t+.83),(63,146,1280,720-380*p))
    if p<=.001:return
    # The player's display stays smooth while an interaction can still fail.
    # The second half is explicitly conditional; this run had no network issue.
    centered(c,'方块回弹示意',701,536,34,OCEAN,'Bold',670,p)
    for m,(label,start) in enumerate((('放下一块',10.31),('等待确认',11.71),('方块又消失',13.81))):
        a=soft(t,start,.7)
        if a<.001:continue
        x=313+389*m
        if m:
            line(c,(x-279,672),(x-279+168*a,672),alpha(FOG,a),5)
            dot(c,x-279+168*a,672,6,alpha(SEA,a))
        _block(c,x,695,48,0xff29748b,a)
        show=ss(t,start+.27,.57)
        if m==2:show*=1-ss(t,14.59,.64)
        _block(c,x,648,48,0xffd78e39,show)
        centered(c,label,x,792+8*(1-a),38,ALERT if m==2 else SEA,'Bold',303,a)

def _meter(pl,c,t):
    sec=max(0,min(5,t-.65))
    expand=ss(t,9.20,1.03)
    # Live game and measured data paired on one sheet. After the walk the
    # actual note pulls up below it without obscuring the vanishing point.
    slot=(80,160,1246,334-180*expand)
    _road(c,pl,CLIP_ZERO+sec,slot)
    x=114;stride=58.4
    base=786-181*expand
    off=base-215
    tx(c,'实测前 5 秒',x,off,32,OCEAN,'Bold','l',345)
    tx(c,'每格内最慢的一帧 · 每格 0.25 秒',1294,off,30,SEA,'Medium','r',514)
    line(c,(x,base),(x+20*stride,base),FOG,3)
    for j in range(6):
        a=x+j*4*stride
        line(c,(a,base+3),(a,base+11),FOG,3)
        centered(c,str(j)+' 秒',a,base+34,27,OCEAN,'Medium',92)
    for m,p in enumerate(PEAK):
        v=ss(t,.65+(m+1)*.25,.28)
        col=ALERT if m==13 else SEA
        _voxel(c,x+stride*m+5,base-2,47,p*.634*v,col)
    q=1-ss(t,5.69,.68)
    if q>0:
        a=x+stride*4*sec
        line(c,(a,base-159),(a,base),alpha(BAY,q*.53),3)
        dot(c,a,base-5,7,alpha(white,q),alpha(BAY,q),4)
    k=soft(t,4.04,.56)
    if k:
        # The spike is labelled beside it, never over the gameplay.
        end=x+stride*13+3
        line(c,(end-128*k,base-154),(end-3,base-154),alpha(ALERT,k),4)
        tx(c,'直走时，一帧用了 246 毫秒',end-145,base-141,35,ALERT,'Bold','r',574,k)
    if expand>0:
        h=178*expand
        # The actual note contains the first two lines of this run's report.
        c.save()
        try:
            rc(c,92,849-h,1222,h,12)
            pic(c,_photo('field-bench-note'),92,671,1222,178,src=(27,98,587,85.5))
            f=ss(t,10.6,.5)*(1-ss(t,13.4,.4))
            g=ss(t,13.65,.5)*(1-ss(t,16.1,.5))
            h=ss(t,16.52,.5)*(1-ss(t,19.02,.35))
            for r,col,p in (((34,118,80,21),BAY,f),((122,118,112,21),ALERT,g),((34,141,524,22),SEA,h)):
                if p>.001:
                    a,b,w,z=r
                    box(c,92+(a-27)*1222/587,671+(b-98)*178/85.5,w*1222/587,z*178/85.5,8,None,alpha(col,p),5)
        finally:c.restore()

def _joinresult(pl,c,t):
    """Actual on-screen summary and filename. The middle lines contain a raw
    path and a third-party URL. They must never enter the destination bitmap."""
    im=_read(pl,'rreportSaved',min(1.30,t*.26))
    for y,label,rect,stage,col in (
       (191,'先看到帧率摘要',(5,745,925,33),0,BAY),
       (539,'再等联合报告的文件名',(5,936,925,24),1,SEA)):
        k=soft(t,0 if not stage else 2.5,.69)
        if not k:continue
        centered(c,label,704,y+22*(1-k),42,col,'Bold',1146,k)
        x=96;top=y+64+15*(1-k)
        h=rect[3]*1214/rect[2]
        pic(c,im,x,top,1214,h,k,src=rect)
        centered(c,'平均帧率和低帧会先出现' if not stage else '这次的压缩包以 3143.zip 结尾',
                 705,top+h+78,36,DEEP,'Medium',1131,k)
        if stage and k>.96:
            p=ss(t,4.68,.6)
            box(c,x+757,top-12,452,55,9,None,alpha(SEA,p),5)
    line(c,(117,459),(1277,459),alpha(FOG,.74),3)

def _report_files(c,j,t,u):
    if j==0:
        _still(c,'field-instance',u,
               ((0,523,386,863),(2.4,530,427,696),(5.6,477,529,457),(8.65,458,535,413)),
               ((.42,2.34,(501,158,110,26),BAY),(2.86,4.84,(331,520,74,21),BAY),
                (4.94,8.78,(332,540,130,22))))
    elif j==1:
        _still(c,'field-preview-ex',u,
               ((0,551,312,804),(2.1,535,226,669),(4.02,484,248,477),
                (6.56,701,253,483),(9.48,610,253,655)),
               ((.38,1.86,(480,159,117,26)),(2.01,4.86,(331,266,165,24)),
                (5.17,7.13,(732,265,127,26)),(7.34,9.53,(333,265,522,26),BAY)))
    elif u<3.04:
        _still(c,'field-preview-ex',u,
               ((0,610,253,655),(2.99,592,248,626)),((.06,3.03,(330,221,485,46),BAY),))
    else:
        _still(c,'field-spark',u,
               ((3,582,290,745),(5.21,490,240,536),(7.41,603,307,675),(9.81,695,290,480)),
               ((3.38,6.28,(481,159,119,26)),(6.59,8.21,(328,265,524,25)),
                (8.22,9.97,(588,264,125,26),BAY)))

def _manual(pl,c,k,t,j,u):
    # Chat areas use tight *original* pixels, including the final matched
    # '--save-to-file'. Do not highlight spark's generic upload shortcut.
    name,enter,typed,end,cut,hint={
        19:('rlessonSpark',8.96,7.18,10.33,7.72,438),
        20:('rlessonStop',9.57,4.74,9.85,7.80,438),
        21:('rlessonCancel',8.27,4.37,5.36,4.57,277)
    }[k]
    if j==0:
        a=arrival(((0,0),(enter*.73,typed*.95),(enter,typed)),t,False)[0]
        im=_read(pl,name,a)
        # Never include a previous command's default upload shortcut above
        # the chat input, the channel list, or other chat history.
        _screen(c,im,(894,428,1430),t,area=(102,72,1451,617),slot=(86,166,1234,373))
        y=622
        centered(c,'手动采样   /   按 T 后输入',704,585,32,OCEAN,'Medium',1062)
        rh=50;rw=533;scale=1168/rw
        pic(c,im,119,y,1168,rh*scale,src=(0,1029,rw,rh))
        h=ss(t,enter*.76,.32)
        if h:
            box(c,125,y+11,(hint+3)*scale,89,12,None,alpha(SEA if k!=21 else ALERT,h),6)
        legend={19:'start    开始         --save-to-file    存到本机',
                20:'stop    停止         --save-to-file    存到本机',
                21:'cancel    放弃这次手动采样'}[k]
        centered(c,legend,700,795,37,DEEP,'Bold',1160,soft(t,.55,.5))
    else:
        # Hand-entered stop and cancel are independent examples.
        a=arrival(((0,cut),(.87,cut+.02),(6.4,end)),u,False)[0] if k!=21 else arrival(
          ((0,4.6),(3.73,4.65),(3.74,4.95),(9.67,5.23)),u,False)[0]
        saving=k==20 and u<1.79
        if saving:a=5.13+u
        if k==20 and u>=5.21:
            _still(c,'field-spark',u,((5.21,592,247,750),(7.91,606,253,620)),
                   ((5.35,7.04,(485,162,109,24)),(7.08,9.32,(331,266,536,52),BAY)))
            return '文件夹截图'
        im=_read(pl,name,a)
        if k in (19,20) or u<3.74:
            # One chat line at a time. Do not crop the final confirmation
            # against a screen edge or accidentally show a private path.
            src,explanation,col={
              19:((5,797,506,30),'正在采样，可以回到游戏',SEA),
              20:((5,822,478,32),'保存完成，再去文件夹核对',SEA),
              21:((5,930,441,30),'这次手动记录已取消',ALERT)
            }[k]
            if saving:
                src=(5,928,681,34)
                explanation='还在保存，等提示变化'
            _screen(c,im,(803,405,1486),t,area=(91,79,1502,576),slot=(86,166,1234,362))
            centered(c,'聊天栏提示',703,579,34,OCEAN,'Medium',1100)
            h=1174*src[3]/src[2]
            pic(c,im,116,627,1174,h,src=src)
            box(c,108,619,1190,h+16,9,None,alpha(col,ss(u,.15,.44)),5)
            centered(c,explanation,704,782,39,col,'Bold',1172,soft(u,.45,.48))
        else:
            # A cancellation exception really followed the confirmation.
            _screen(c,im,(540,705,1080),t,((12.85,17.89,(8,682,969,265),ALERT),),
                    (0,231,1175,794))
    return '命令实拍 · 另一次' if k==21 else '手动命令实拍'

GUIDE={
 14:(('先看画面','转头看路边','整幅画面跟不上','走动时也有就一起记下','下一步','13A 记录这一段操作'),
     ('再看互动','画面顺，方块回弹','也要查联机情况','问问同伴是否同时遇到','别急着改画质','把时间和所选线路交给管理员')),
 15:(('暂停菜单','Esc','左上角的性能诊断','保持出现问题时的画质','按平时的方式走','不用为了测试降低画质'),
     ('首选','联合记录','一次点上面这一项','帧耗时和采样一起记录','如果只想看掉帧','下方只记录慢帧，不含 spark')),
 16:(('预热后','重走刚才的路','留意哪一刻最卡','保持游戏在前台','别急着退出','帧率摘要会先出现'),
     ('完成标志','联合报告已生成','记下 .zip 前的数字','帧率统计和采样先后结束','只出现帧率摘要','等一会再查报告目录')),
 17:(('和 mods 同一层','motiquies-bench','这次记录放在这里','在启动时选的实例里找','不记得路径','13 从版本设置找起'),
     ('看文件类型','压缩文件夹','核对 3143 和时间','这里展示的是这一次的编号','每次编号不同','找自己的报告，别照抄'),
     ('报告不完整时','先留已有的文件','文本和表格都能用','采样文件在 config 下的 spark','有两次采样时','按日期和时间找对应的')),
 18:(('一段行走记录','平均 58.80 帧','一帧等了约 0.25 秒','柱子越高，那一帧用时越长','同一次记录','柱子能定位时间，不能判定原因'),
     ('理解低帧','1% Low  20.58','最慢的 1% 有多慢','这次共记录 3529 帧','对照条件','同一路线，同一分辨率和限帧')),
 19:(('!可选分支','已选联合记录','直接跳至反馈示例','两种采样只选一种','需要手动记录时','检查 sparkc 末尾的 c'),
     ('正在记录','running','回到游戏重现卡顿','记下发生时间和动作','还需要手动停止','留结果看保存，放弃看取消')),
 20:(('要保留结果','stop','保留 --save-to-file','照下面的完整一行输入','先存到本机','不要照抄聊天里的上传指令'),
     ('保存完成','save complete','再看修改日期','文件后缀是 .sparkprofile','已经保存完成','跳过取消，直接看反馈示例')),
 21:(('!不留结果时','cancel','仍在手动记录才用','保存和放弃二选一','已保存的那次','不用再执行取消'),
     ('!取消示例','先看到 cancelled','随后出现红字','取消后不会保存采样','若你也遇到','留下完整提示，按 13 找日志')),
 38:(('怎样描述一次卡顿','沿这条街直走','约第 3 秒顿了一下','1920 × 1080，限 60 帧','再说出现频率','只在首次经过，还是每次都有'),
     ('!发送前检查','只选同一次','用时间核对文件','日志或报告可能含私人信息','不清楚怎样检查','看 13，先描述再交副本'))
}

def _bench(pl,c,k,t,j,u):
    label='游戏实拍'
    if k==14:
        _response(pl,c,t)
        label='教学存档实拍' if not j else '方块回弹示意'
    elif k==15:
        a=arrival(((0,27.22),(1.5,28.34),(7.48,30.20),(10.21,31.02),(16.0333,32.6)),t,False)[0]
        pose=arrival(((0,788,443,1576),(2.15,788,443,1576),(3.93,399,212,784),
                      (6.35,399,212,784),(7.89,788,443,1576),(10.66,963,489,1097),
                      (15.99,966,476,1097)),t)
        _screen(c,_read(pl,'rlessonWalk',a),pose,t,
                ((2.03,7.28,(10,13,343,69)),(8.87,15.97,(582,391,756,65))),
                (0,0,1576,937),edge=14)
    elif k==16:
        if not j:
            a=arrival(((0,32.60),(1.28,33.29),(9.29,41.30)),t,False)[0]
            pose=arrival(((0,966,476,1097),(1.62,752,618,1452),(3.21,752,618,1452),
                          (4.36,804,421,1329),(9.29,811,427,1310)),t)
            _screen(c,_read(pl,'rlessonWalk',a),pose,t,
                    ((1.26,3.41,(7,822,460,30)),),(0,0,1576,1050),edge=14)
        else:
            _joinresult(pl,c,u)
            label='同次结果 · 略过等待'
    elif k==17:
        _report_files(c,j,t,u)
        label='同次报告 · 目录截图'
    elif k==18:
        _meter(pl,c,t)
        label='实拍回放与同次数据'
    elif k in (19,20,21):
        label=_manual(pl,c,k,t,j,u)
    elif k==38:
        if not j:
            # The recorded street and a proportionally cropped summary are
            # evidence from this run. Never invent an in-game chat response.
            _road(c,pl,35.80+min(4.91,t),(82,165,1242,386))
            p=ss(t,.53,.91)
            centered(c,'沿街直走，开始记录约 3 秒后顿了一下',705,615+17*(1-p),44,DEEP,'Bold',1167,p)
            s=soft(t,3.6,.71)
            centered(c,'1920 × 1080     ·     限 60 帧     ·     渲染 8 区块',705,707+14*(1-s),39,SEA,'Medium',1143,s)
            centered(c,'再说明自己的光影开关、地点和出现次数',705,792,32,OCEAN,'Medium',1113,ss(t,5.6,1))
            label='实拍与反馈示例'
        else:
            _still(c,'field-preview-ex',u,
                   ((0,549,296,811),(2.63,537,255,504),(5.05,696,252,514),(8.94,574,266,757)),
                   ((1.73,3.88,(331,266,164,23)),(4.28,6.12,(585,264,136,29)),
                    (6.54,8.94,(330,264,539,26),ALERT)))
            label='同次报告 · 目录截图'
    detail=GUIDE[k][j]
    if k==20 and j and u<1.79:detail=('暂时别退出','正在保存','Stopping the profiler','再等下一条提示','稍后看到','save complete')
    _companion(c,detail,j,len(GUIDE[k]),t,u,1)
    return label

def draw(pl,b,c,fr):
    i=pl.i
    episode=getattr(i,'episode','')
    if episode not in ('13','13A'):return False
    k=i.index
    if k not in (LOG if episode=='13' else BENCH) or i.ch!=(11 if k==38 else 13):
        return False
    j,u,d=where(i,fr)
    t=fr/60
    c.clear(white)
    c.save()
    try:
        mat.bed(c,i.ch,t+2.)
        x,y,w,h=VIEW
        mat.card(c,x-9,y-9,w+18,h+18,28,white,1,1.12)
        label=(_logs if episode=='13' else _bench)(pl,c,k,t,j,u)
        _label(c,i,label,t)
    finally:
        c.restore()
    subtitle(c,i,fr,False)
    return True
