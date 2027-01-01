"""Reader-first edition. The previous 60 Hz master and its regression tests remain intact.

IDs are stable references, not a sequence to watch from beginning to end. Keys of the
form 2/1-4 refer to contiguous source sections (including their native clocks).
"""
from dataclasses import dataclass
from pathlib import Path
from copy import copy
from routes import G, ITEMS, T, scaled as original, OUT, SUB, PART
from cut import Cue
import re
import trail_map
import returning

@dataclass
class Route:
    key: str
    source: int
    title: str
    lead: str
    premise: str
    sections: str
    landmarks: str
    end: str
    links: str

ROUTES = [
    Route('00',0,'总路线图','按经验和设备选，熟悉 MC 从 07 开始',
          '熟悉 MC、第一次来本服，跳过 01 至 06，从 07 了解本服机制。已绑定的老玩家直接看 10。','','',
          '选一条适合自己的路线','02 电脑安装|06 安卓安装|10 老玩家更新'),
    Route('01',1,'电脑零基础','第一次用鼠标、键盘和文件夹',
          '只拿练习文件试手。学会解压后，核对原件还在，再把多出来的练习副本放进回收站。',
          '1/0-19 @practice',
          '0 鼠标和键盘|2 启动器和实例|5 查看电脑配置|12 看空间、找下载|17 解压和整理练习文件',
          '记下内存和可用空间，练习副本用完再清理',
          '02 准备好了|01A 电脑总弹窗|10C 练习做完了'),
    Route('02',2,'电脑第一次安装','Windows 电脑用 PCL2 便携版',
          '用电脑从头装，跟着这一集就好。已经玩过请先看 10。下载卡住看 12，遇到拦截看 11。',
          '2/0-2 2/4-7 2/10-17 2/20-26 2/29 2/32',
          '0 从官网下载|7 全部解压缩|10 运行启动脚本|15 选游戏、取网名|21 启动并核对版本',
          '下次从解压后的文件夹启动。确认装好，再清理多下的 ZIP',
          '07 已进主菜单|12A 启动器下载失败|10C 清理多余下载'),
    Route('03',3,'已有 PCL2','直接导入标准 ZIP',
          '已经有 PCL2 才走这条路。导入标准 ZIP 时保留压缩包原样。已有同名游戏就另取新名。',
          '3/0-9 3/15',
          '0 下载标准 ZIP|3 核对文件|4 在 PCL2 导入|6 选账号和网名|10 核对实际版本',
          '新游戏能重新打开，确认旧资料齐全再整理',
          '07 已进主菜单|04 无法导入|10B 导入旧资料'),
    Route('04',4,'已有 HMCL','用 HMCL 安装整合包',
          '保留标准 ZIP 的压缩状态。已有同名游戏就另取新名，确认原来的资料能打开再清理副本。',
          '4/0-4 4/6-8 4/10-11 4/17',
          '0 下载标准 ZIP|3 核对文件名|5 本地安装整合包|8 账号和启动|10 看主菜单版本',
          '记住新实例的位置，正常退出后再打开一次',
          '07 已进主菜单|12A 下载或 Java 失败|10B 导入旧资料'),
    Route('06',6,'安卓手机安装','从手机上的三个文件到游戏主菜单',
          '只跟这一集操作。两个 APK 分别安装，标准 ZIP 留给 Zalith 2 导入。手机上已有旧游戏，先看 10。',
          '6/0-31',
          '0 手机能不能玩|2 下载和安装两个应用|8 导入 ZIP 和账号|16 选择渲染器和内存|27 启动与触控',
          '重新启动能进主菜单，再清理下载目录里多余的安装包',
          '07 进服绑定|12B 闪退或黑屏|10C 手机清理'),
    Route('07',7,'进服、绑定和登录','熟悉 MC？直接从这一集了解本服机制',
          '进群绑定用 QQ 正式群或 Discord 的 #bot-calls。游戏密码只在游戏里输入，不能发到群里。',
          '7/0-6 7/10-23 7/25',
          '0 找到正式群|4 先选一条线路|7 复制绑定指令|11 发到 QQ 或 Discord|15 注册、登录和核对',
          '以后仍用同一账号和玩家名进入',
          '08 第一次走动|12C 连不上或反复绑定|10 更新游戏'),
    Route('08',8,'第一次走进世界','先站稳，再试移动、查配方和聊天',
          '出生点可能和画面不同。先找安全的位置练习。多人游戏里打开菜单，周围的世界仍在运行。',
          '8/0-14',
          '0 电脑和手机移动|3 物品和配方|9 文字与语音聊天|12 画框翻译|14 安全退出',
          '物品上按 R 看配方，语音菜单用 V，按住 F1 说话',
          '09 调画面和地图|13A 走动时掉帧'),
    Route('09',9,'画面优化与地图','先调流畅度，再按需打开功能',
          '记下原来的数值。每次只改一项，回同一地点转身走一遍。没改善就改回来。地图和远景可以保持关闭。',
          '9/0-20',
          '0 打开视频设置|3 优化和功能的区别|10 安卓轻量模式|13 开关同步与远景|17 预载和地图黑块',
          '同一个地点、同一个动作，才容易看出差别',
          '13A 仍然卡顿|08 回到游戏'),
    Route('10',10,'自动更新','老玩家先用原来的游戏',
          'Motiquies 整合包自带自动更新。旧玩家先开原来的实例，通常不用重装。已经另装了新版，直接看 10B。',
          '@whyupdate 10/0-2 @switch 10/3-4 @updated',
          '0 先看实际版本|1 复制原实例|4 看进度和剩余重启|5 打开自动更新|7 验收后再清理',
          '到游戏主菜单核对实际版本，启动器里的名称可能一直不变',
          '10A 更新失败|10B 新实例导入|10C 核对后清理'),
    Route('10A',10,'更新没有完成','把没开更新、下载中断和回退分开处理',
          '先保留现有游戏和本次日志。网络失败和启动回退处理方法不同，不要反复覆盖安装。',
          '@failed 10/5 @fallback 13/11',
          '0 没出现进度|1 进度中断怎么办|2 恢复保护和重试|3 找到更新日志',
          '恢复后仍用原实例启动，确认游戏内的版本',
          '10 继续更新|10B 已另装新版|13 保留证据'),
    Route('10B',10,'找回原来的资料','另装新版或换设备时，在新游戏里导入',
          '能在原实例更新就不用迁移。换了实例，请保留旧资料和新版已有存档，确认两边都有可用副本再导入。',
          '10/6-10',
          '0 旧游戏文件夹地址|1 手机访问权限|2 新版选项里开始|3 逐项选要带走的资料|4 同名路标和导入结果',
          '打开真正需要的存档和路标。齐全后再清理冗余副本',
          '10C 可以整理了|13 缺东西先求助|07 回到服务器'),
    Route('10C',10,'清理多余副本','新游戏确认好用，再有选择地腾空间',
          '先启动一次正在用的游戏。分清现用实例、唯一备份、重复下载。资料没找齐，先不要动原件。',
          '@identify @verifycopy @bin @phonebin @backout',
          '0 认出正在用的目录|1 核对存档和设置|2 电脑先放回收站|3 手机只清多余下载|4 复查、还原与释放空间',
          '现用资料和可恢复的备份都要留，清理只处理确认多余的文件',
          '10B 缺少旧设置|07 重新进服|13 不确定先问'),
    Route('11',11,'文件被拦截','下载消失、发布者未知或风险提示',
          '看清提示里的文件名和来源。遇到病毒、隔离或来源不明先停止。不要把整个磁盘加成例外。',
          '11/4-5 11/9-10 11/21-22',
          '0 先看文件来源|1 未知发布者|2 威胁或隔离|4 哪个软件弹的窗|5 下载后文件消失',
          '来源和校验都通过，仍报风险就保留提示并求助',
          '11A 比对文件|11B 联网询问|13 提交反馈'),
    Route('11A',11,'核对下载文件','核对同一版本和包型的 SHA-256',
          '只比较同一版本、同一种包的两串结果。数字一致只能说明文件与参考值相符，还要确认来源可靠。',
          '11/11-17',
          '0 一份 ZIP、一份校验值|1 打开 PowerShell|2 输入命令|3 粘贴路径并运行|5 比较结果',
          '不一致就停止使用这份文件，重新从官网获取',
          '12 下载失败|11 仍然有风险提示|02 继续电脑安装'),
    Route('11B',11,'防火墙提示','分清游戏主动联网和允许别人连进来',
          '没弹窗不用专门去改。先用原来的设置连一次，能进服就照常玩。不认识的程序先不要授权。',
          '11/6-8',
          '0 哪个程序在询问|1 已经点过取消|2 确有需要再复查',
          '能进服就不用再改。网络异常先核对报错内容',
          '07 返回进服|12C 依然连不上'),
    Route('12',12,'整合包下载失败','浏览器里没有下载、速度停住或解压报错',
          '下载还没交给启动器时看这里。已经在下载模组就看 12A，进游戏后更新报错看 10A。',
          '@download 2/3 11/0-3 12/0-1 11/18-19',
          '0 看失败发生在哪|1 换同一包的线路|2 找到下载和后缀|6 缺少 ZIP 或损坏|8 打开方式不对',
          '下载完成后回安装步骤，便携版解压，标准 ZIP 原样导入',
          '02 电脑安装|06 手机安装|11A 核对完整性'),
    Route('12A',12,'启动器装到一半','模组、Java、依赖下载和重复起名',
          '能打开启动器，安装任务却没有完成。先看失败文件和错误文字，再选与自己启动器对应的一段。',
          '12/2-9 2/18-19 2/27-28 4/5 4/9 3/10 3/11-12',
          '0 看哪个文件失败|1 PCL2、HMCL 和手机|5 需要手动下载模组|8 又让填写版本名|10 Java、内存与语言',
          '回到刚才的实例继续，不用重新下载整个整合包',
          '02 便携版|06 安卓手机|13 留下日志'),
    Route('12B',12,'手机启动失败','内存、渲染器、黑屏和闪退',
          '先保存刚才的日志。记下手机型号、渲染器和最后看到的画面。不要清除启动器数据。',
          '12/10-17',
          '0 元数据和版本|2 认出内存不足|4 黑屏或花屏|5 分辨率和远景|7 模组和物理报错',
          '每次只改一项，重启同一份游戏验证',
          '06 回到手机设置|13 提交闪退日志'),
    Route('12C',12,'进不了服务器','选线路、输入地址、验证失败和版本不符',
          '列表有线路，先选一行，再点「加入服务器」。误进输入地址的页面可以取消，不用重新添加服务器。',
          '7/7-9 7/24 7/26 12/18',
          '0 直接输入地址的用途|2 超时换线路|3 正版验证失败|4 又让绑定|5 认报错，找日志',
          '用原账号和原名重连。版本不符就回主菜单检查',
          '07 返回绑定|10 查看更新|13 仍无法进入'),
    Route('13',13,'找到日志再求助','按出错的位置找这一次记录',
          '先别重开，可能会覆盖上一次日志。拍下完整提示，记下时间。只分享已经检查过、遮好隐私的副本。',
          '13/0-4 13/6-12 13/21-22',
          '0 记录问题|2 启动器还在下载|5 安卓闪退|7 游戏、更新和联机|12 遮住隐私再反馈',
          '问题解决后，清理为发送而多复制的日志和压缩包',
          '00 返回路线图|13A 反馈游戏卡顿'),
    Route('13A',13,'走动时掉帧','回到出问题的地方记录一次卡顿',
          '先分清画面不连贯和服务器延迟。测试时照平时的方式走动和转头，记录一次就好。',
          '13/13-20 @report',
          '0 画面还是网络|1 开始记录|3 找到报告|5 单独使用 Spark|8 安全分享和整理',
          '保留正在排查的那份，处理完再清理多余导出',
          '09 回到画面选项|13 发送求助信息'),
    Route('01A',14,'总弹窗，工具被换了','先卸载不需要的软件，再按需替换',
          '开机评分和提速推广可以直接关闭。遇到真实风险警告先停。接下来先保护资料，卸载不用的工具，再装需要的。',
          '14/7 14/0-2 14/4 14/3 14/5 14/6 14/9 14/11 14/8 14/10 14/12',
          '0 按用途认工具|3 先保护资料|6 360 压缩|7 好压|8 浏览器和重启',
          '重启复查网页、解压和实时保护。确认资料齐全才清理副本',
          '02 继续安装|10C 清理副本|02B 保留 360'),
    Route('02B',15,'保留 360 安装','保留现有软件时，只走 PCL2 便携版',
          '以 360 和 PCL2 便携版为例。遇到威胁提示先截图核实，别关闭防护或清空隔离区。',
          '15/0-20 15/23',
          '0 浏览器和推广提示|2 保存和解压|5 运行和实拍报错|9 安装到启动|13 网名和首启',
          '遇到拦截时先留好记录，正常启动后再清理多余下载',
          '07 能进主菜单|11 文件被拦截|01A 想换工具'),
]


# Only educational diagrams live here. They never depict a fabricated software window.
INTERLUDES = {
    'practice':('收好自己的文件',[
        ('原文件留在原处','打开练习文件夹，看看能否找到刚才解压出来的内容。原来的压缩包还在吗？'),
        ('只移走练习副本','先关掉打开的文件。确认副本不再需要，选中练习副本，按一次 Delete 键，看看提示。'),
        ('能从回收站还原吗','只同意移到回收站。选错了，到回收站右击原文件，点「还原」。如果提示永久删除，先取消。')]),
    'whyupdate':('老玩家先打开原来的游戏',[
        ('用原来的启动器','Motiquies 有自动更新。桌面上的快捷方式和启动器里的游戏名称可能一直没变。'),
        ('进游戏看实际版本','打开平常玩的那一项。认主菜单左下角的 Motiquies 版本，和官网下载页对照。'),
        ('已经相同就能继续','如果版本一致，而且没有待完成的更新提示，照常玩。已经另装了一份？到 10B 导入原来的资料。')]),
    'switch':('看进度，也看还需启动几次',[
        ('过渡版还没到终点','看到「正在升级」或「过渡版」，还没更新完。把目标版本和这一轮要做的事看清楚。'),
        ('每次都选同一个游戏','等它提示退出，正常退出，等游戏关完再启动原来那一项。还有几次以画面提示为准。'),
        ('没有提示就先核对','有的旧界面没有次数。记下进游戏后的版本，下一次仍然不变、提示回退或失败，就转到 10A。')]),
    'updated':('游戏进得去，资料也要对',[
        ('先走一遍熟悉的路线','在主菜单检查实际版本，用原玩家名重新连接。再看地图、按键、收藏和原来的设置。'),
        ('多出的副本最后再清','正常退出后再开一次。确认资料齐全，保留一份能恢复的备份，再看 10C 清理多余副本。')]),
    'failed':('更新停在哪里',[
        ('启动器里还是旧名字','先打开游戏。主菜单已经是官网当前版本，就不用改名或删除原游戏。'),
        ('游戏里没有开始更新','在游戏选项看自动更新是否开启。正常退出后再启动同一个实例。仍不动，先保留原目录。'),
        ('卡住时记下这一屏','记下当时的版本、进度和报错。连官网也打不开，先检查网络。启动器下载模组失败看 12A。')]),
    'fallback':('已经回退，别删原游戏',[
        ('先保存失败记录','回退会保护原来的文件。先记下失败画面，留好更新记录。不要自己删掉更新目录来解除保护。'),
        ('排除问题再重试','检查磁盘空间、网络和安全软件记录。新版在失败后才会显示「重新尝试自动更新」。确认后只试一次。'),
        ('旧版没有这个按钮','如果看不到或再失败，保留原游戏。把新版装到新位置，按 10B 导入资料。反馈时带上这一次的日志。')]),
    'identify':('找出正在用的那一份',[
        ('在启动器里打开目录','在你刚才启动成功的那一项旁边，找「游戏目录」或文件夹按钮。把打开的位置记下来。'),
        ('正在用的目录保留','不要根据文件夹名称里的旧版本号删除。便携版可能把启动器和游戏都放在同一个文件夹。')]),
    'verifycopy':('多一次核对，少一次返工',[
        ('重新进游戏试一遍','按原来的键位操作，打开地图和收藏，查看自己的单人存档。退出后再开一次，确定改动能保存。'),
        ('留一份能还原的备份','缺东西就停下来，回 10B 查导入来源。只有一份的存档、截图和路标先别动。外接盘也可能直接永久删除。')]),
    'bin':('电脑先处理多余下载',[
        ('按名称和位置确认','进入「下载」，只选确认不再需要的重复安装包。存在新文件不代表旧目录就能删。'),
        ('先移到回收站','右击重复的下载文件，点「删除」。确认去处是回收站。遇到永久删除提示，先取消。')]),
    'phonebin':('手机只动下载副本',[
        ('在文件管理里找下载','应用能正常打开，游戏也能进，再核对「下载」里的 APK 和 ZIP。这里放的是安装文件。'),
        ('别清除应用数据','只选不需要的重复下载。别点清除应用数据，别动游戏目录。手机未必有回收站，拿不准就先保留。')]),
    'backout':('确认能恢复，最后才释放空间',[
        ('删错了立刻还原','在电脑上打开回收站，按原位置核对，右击选「还原」。手机若有「最近删除」，也先在里面找。'),
        ('只彻底删除核对过的副本','再次确认原游戏和备用资料都能打开。只从回收站删除核对过的副本，不要顺手清空别人的文件。')]),
    'download':('先看是哪一步停住',[
        ('浏览器还没下完','整合包本身还在下载，接着看本集。国内网络访问 GitHub 有时不稳定，先试官网的中国线路。'),
        ('下载完才报错','启动器在补模组或 Java 失败看 12A。游戏打开以后更新失败看 10A。文件突然消失或被隔离看 11。')]),
    'report':('把卡顿和当时的动作放在一起',[
        ('补上重现动作','说清楚是站着、走动还是转头，地点、画面设置、是否开了光影。附上对应时段的一份记录。'),
        ('只交必要的文件','分享前检查隐私。确认反馈已收到，再清掉自己多导出的副本，保留需要对照的那份。')])
}

def supplement(kind):
    title, pairs = INTERLUDES[kind]
    row=G[11]
    idx=len(row)
    from cut import timing
    c=Cue("step",11,idx,"*extension^"+",".join(str(max(375,timing(t)+48)) for _,t in pairs),
          title,[k for k,_ in pairs],[t for _,t in pairs])
    c.topic=title
    c.lineno=0
    c.start=ITEMS[-1].start+ITEMS[-1].frames
    c.nsteps=idx
    c.globalidx=len(ITEMS)
    c.interlude=kind
    ITEMS.append(c)
    if isinstance(row,list): row.append(c)
    else: row[idx]=c
    return 11,idx

def entries(seq):
    for block in seq.split():
        if block.startswith('@'):
            yield supplement(block[1:]), (11,-1)
            continue
        source, indexes=block.split('/')
        a, _, b=indexes.partition('-')
        for j in range(int(a), int(b or a)+1):
            yield T[int(source)].path[j],(int(source),j)

def stamp(f):
    f.name=f.key+'-'+f.title
    f.file=OUT/(f.name+".mp4")
    f.sub=SUB/(f.name+".zh-CN.srt")
    f.intimes={}
    t=f.totalintro
    for k in f.path:
        if k in f.intimes: raise ValueError((f.key,'duplicate',k))
        f.intimes[k]=t
        t+=G[k[0]][k[1]].frames
    f.finish=t
    f.length=t+f.ends

def build():
    trail_map.install()
    from review_repair import patch_take,REAL
    from review_tools import prepare
    for k in REAL:patch_take(G[3][k])
    prepare(G[3][33])
    films={}
    for spec in ROUTES:
        f=copy(T[spec.source])
        f.key=spec.key
        f.title=spec.title
        f.lead=spec.lead
        f.premise=spec.premise
        f.spec=spec
        pairs=list(entries(spec.sections))
        f.path=[k for k,_ in pairs]
        f.sections=dict(pairs)
        stamp(f)
        if f.no:
            f.points=[]
            for s in spec.landmarks.split('|'):
                ordinal,name=s.split(' ',1)
                f.points.append((f.intimes[f.path[int(ordinal)]],name))
        f.links=[tuple(e.split(' ',1)) for e in spec.links.split('|')]
        assert 2<=len(f.links)<=3
        films[f.key]=f
    for f in films.values():
        if f.key not in [a.key for a in T]:
            T.append(f)
    return films

from review_script import revise_item, revise_films
FILMS=revise_films(build())
# Live-action supplements are assembled by field_cinema, and need only a title
# and palette here. They are not copies of the main lessons in FILMS.
for tag_,title_,base_ in [('01B','防护接替','11'),('01C','常用工具','02'),('01D','可选复查','13')]:
    if tag_ not in {f.key for f in T}:
        from types import SimpleNamespace
        T.append(SimpleNamespace(key=tag_,title=title_,color=FILMS[base_].color))
SLOTS={f.key:i for i,f in enumerate(T)}

def section(f,item):
    from copy import deepcopy
    pos=f.sections[item.ch,item.index]
    it=original(item,pos[0]) if pos[1]>=0 else deepcopy(item)
    it.film=f.no
    it.which=pos
    it.episode=f.key
    if pos[1]<0:it.topic=f.title
    if it.episode in ('02','03','04') and pos[1]==1:
        it.sub[0]='下载页会写当前版本。画面录于 3.5.0，跟做时下载官网当前版本。'
    if pos in ((3,15),(4,17)):
        it.sub[0]='看左下角 Motiquies 后的实际版本，和官网核对。旁边的 1.21.1 是游戏本体版本。接着看 07。'
    if pos==(1,4):it.sub[0]='看游戏左下角 Motiquies 后的版本。启动器里写着的名字，不一定会跟着更新。'
    if pos==(6,12):it.sub[0]='新安装可用默认名 Motiquies。同名已经有了？先保留原游戏，给新实例起一个不同的名字。'
    if pos==(6,15):it.sub[1]='这里用的是演示名。再点下方版本名称，选择刚才安装的那一项。'
    if pos==(6,30):it.sub[0]='在游戏主菜单左下角找 Motiquies 后面的数字，再和官网当前版本对照。'
    if pos==(8,10):
        it.sub[0]='从 3.5.1 起，默认按 V 打开语音菜单。第一次点「继续」设置。只打字聊天，点「取消」就好。'
        it.sub[2]='按 V 回到语音菜单，点左边「设置」可改设备和音量。按键改过的，到「按键绑定」里查看。'
    if pos==(7,7):
        it.title=it.heading='什么时候用「直接输入地址」'
        it.sub[0]='「直接输入地址」只在自己填地址时用。旧画面里这个按钮叫「直接连接」。'
    if pos==(10,3):it.sub[1]='例如「正在升级到 3.5.0」表示还在过渡。看目标版本，留在这页等更新。'
    if pos==(10,4):it.sub[1]='看游戏左下角，后面可能还有一轮。等实际版本和官网相同、没有待完成的更新，再进服。'
    if pos==(10,8):it.sub[0]='打开刚装好的新版。要把旧资料带进来，先从新游戏的主菜单点「选项」。'
    if pos==(10,10):it.sub[3]='重启核对按键、路标、JEI 收藏和单人世界。有遗漏看 13，全部正常再看 10C 清理副本。'
    from student_words import apply as player_copy
    return player_copy(revise_item(it))

def select(key):
    from atlas_extensions import activate_hooks
    activate_hooks(key)
    import titles,series_edit,package_film,silent
    f=FILMS[key]
    for i in FILMS.values():
        T[SLOTS[i.key]].title=i.title
    returning.tag=lambda idx:T[idx].key
    titles.tag=lambda idx:f.key if idx==f.no else T[idx].key
    if f.no:
        returning.MILESTONES[f.no]=("接下来",f.spec.end,[(SLOTS[k],text) for k,text in f.links])
        if f.key=='01A':
            returning.MILESTONES[f.no]=("动手前，再想一遍",f.spec.end,
                [(SLOTS['01'],'知道是谁装的'),(SLOTS['02'],'留好自己的资料'),(SLOTS['03'],'重启后再试一次')])
    def patched(item,no):
        if no!=f.no:raise ValueError(no)
        return section(f,item)
    series_edit.scaled=package_film.scaled=patched
    silent.T=[f]
    return f

if __name__=='__main__':
    import sys
    for key in sys.argv[1:] or FILMS:
        f=select(key)
        print(key, f.title,round(f.length/60,2))
        for j,(ch,idx) in enumerate(f.path):
            it=section(f,G[ch][idx])
            print(j,it.which,it.heading,' '.join(it.sub))
