"""One source of truth for the self-contained series, lossless timestamps at 60 Hz."""

import quiet
from dataclasses import dataclass
from pathlib import Path
from assemble import timeline
from cut import tc, stamp
import copy
from lesson_ids import tag
from care import revise

ITEMS, G, TOTAL = timeline()
assert TOTAL == 218483
F = 60
OUT = Path("deliver") / "分集"
SUB = Path("deliver") / "分集字幕"
PART = Path("parts") / "series"
for p in [OUT, SUB, PART]:
    p.mkdir(parents=True, exist_ok=True)


def R(ch, a, b=None):
    return [(ch, k) for k in range(a, (b or a) + 1)]


def N(pts):
    return pts


@dataclass
class Film:
    title: str
    lead: str
    path: list
    topics: list
    nextid: int
    step: str
    premise: str
    color: int
    scene: str


intro_pc = R(3, 1, 3) + R(5, 1)
common = R(5, 19, 22)
T = [
    Film(
        "先选一条路线",
        "只看目录，按自己的需要选集",
        [],
        [],
        1,
        "完全不熟悉电脑，先看第 01 集",
        "电脑从 01 或 02 开始，安卓从 06 开始。已经玩过旧版，直接看 10。",
        1,
        "coast-5",
    ),
    Film(
        "电脑零基础",
        "从学会点击，到自己打开压缩包",
        R(1, 9, 10) + R(1, 2, 4) + R(2, 1, 9) + R(3, 7, 9) + R(4, 1, 3),
        [
            (1, 9, "单击、双击、右击和滚轮"),
            (1, 10, "快捷键怎么按"),
            (1, 2, "认窗口、启动器和版本"),
            (2, 1, "查看内存、显卡和磁盘"),
            (3, 7, "找文件、看后缀和解压"),
        ],
        2,
        "先看工具是否合适，再安装",
        "先练鼠标和键盘。弹窗很多或 ZIP 打不开，接着看 01A。",
        2,
        "coast-44",
    ),
    Film(
        "Windows 新手安装",
        "电脑上没有启动器，选 PCL2 便携版",
        R(3, 1, 2) + R(3, 4, 11) + R(4, 1, 21),
        [
            (3, 1, "从官网下载便携版"),
            (3, 6, "找文件和核对后缀"),
            (4, 1, "全部解压、运行启动脚本"),
            (4, 7, "安装、取网名与选择账号"),
            (4, 16, "检查 Java、内存和启动"),
        ],
        7,
        "看到主菜单，接着进服",
        "安装只用一个便携版 ZIP。看到安全威胁先停下，查第 11 集。",
        4,
        "path",
    ),
    Film(
        "用 PCL2 导入",
        "已有 PCL2，手里应当是标准 ZIP",
        intro_pc + R(5, 2, 3) + R(4, 13, 15) + common,
        [
            (3, 1, "从官网下载标准 ZIP"),
            (5, 1, "核对 CurseForge 文件名"),
            (5, 2, "版本选择和导入"),
            (4, 13, "玩家名格式和隐私"),
            (5, 19, "手动下载、语言和版本"),
        ],
        7,
        "接着选线路和绑定账号",
        "部分 PCL2 没有下载功能。遇到这种提示，保留标准 ZIP，改看第 04 集。",
        5,
        "coast-39",
    ),
    Film(
        "用 HMCL 导入",
        "已有 HMCL，使用本地整合包",
        intro_pc + R(5, 4, 10) + common,
        [
            (3, 1, "下载并保留标准 ZIP"),
            (5, 4, "进入下载页和 JavaFX 提示"),
            (5, 6, "从本地导入整合包"),
            (5, 8, "安装、取网名和启动"),
            (5, 19, "手动下载、语言和版本"),
        ],
        7,
        "接着选线路和绑定账号",
        "演示使用 HMCL 3.16.4。其他版本的按钮位置可能略有不同。",
        5,
        "coast-40",
    ),
    Film(
        "用 Prism 导入",
        "从首次设置到添加实例，兼顾英文界面",
        intro_pc + R(5, 11, 18) + common,
        [
            (3, 1, "下载并保留标准 ZIP"),
            (5, 11, "选择语言、添加微软账号"),
            (5, 13, "添加实例和 Import 入口"),
            (5, 16, "确认名称、安装和启动"),
            (5, 19, "手动下载、语言和版本"),
        ],
        7,
        "接着选线路和绑定账号",
        "登录时，只在微软页面完成验证。不要分享登录代码。",
        5,
        "coast-13",
    ),
    Film(
        "安卓手机安装",
        "Zalith Launcher 2 和 Krypton 渲染器",
        R(2, 10, 11) + R(6, 1, 29),
        [
            (2, 10, "手机内存和剩余空间"),
            (6, 1, "下载两个 APK 和标准 ZIP"),
            (6, 7, "导入整合包、取网名"),
            (6, 14, "渲染器、SFPEW 和 Java"),
            (6, 21, "分配内存、启动和触控"),
        ],
        7,
        "接着进服和绑定账号",
        "从 motiquies.yuchan.moe 的安卓教程开始。横屏演示录自模拟器。",
        6,
        "coast-53",
    ),
    Film(
        "进服、绑定和登录",
        "电脑和安卓共同的下一步",
        R(7, 1, 9) + R(8, 1, 17),
        [
            (7, 1, "玩家名、社区与线路"),
            (8, 1, "复制游戏给的绑定指令"),
            (8, 5, "用 QQ 正式群绑定"),
            (8, 6, "用 Discord 频道绑定"),
            (8, 8, "重新连接、注册和登录"),
        ],
        8,
        "第一次进入世界，从移动开始",
        "QQ 和 Discord 选一种就好。密码只在游戏里输入。",
        7,
        "coast-116",
    ),
    Film(
        "第一次走进世界",
        "从海滨开始，学会走动、查配方和聊天",
        R(9, 1, 15),
        [
            (9, 1, "电脑和手机怎么移动"),
            (9, 4, "打开背包、搜索物品"),
            (9, 8, "读懂 JEI 配方"),
            (9, 10, "文字与语音聊天"),
            (9, 13, "画框翻译和安全退出"),
        ],
        9,
        "按设备调整画面与地图",
        "海滨是演示地点，你的出生点可能不同。先找安全的地方练习。",
        9,
        "coast-5",
    ),
    Film(
        "画面优化与地图",
        "先调流畅度，再按需打开可选功能",
        R(10, 1, 21),
        [
            (10, 1, "打开视频设置"),
            (10, 4, "优化设置和功能开关"),
            (10, 11, "安卓轻量模式"),
            (10, 14, "地图同步与 DH 远景"),
            (10, 18, "进服前预载和绑定验证"),
        ],
        13,
        "如果还卡，先留一份性能记录",
        "每次只改一项，记住原来的值。远景和地图同步可以保持关闭。",
        10,
        "coast-69",
    ),
    Film(
        "老玩家更新与迁移",
        "保留旧实例，再选更新方式",
        R(11, 1, 17),
        [
            (11, 1, "先做备份、认出个人资料"),
            (11, 4, "自动更新、过渡版本"),
            (11, 7, "卡住、回退和更新器修复"),
            (11, 11, "换设备或另装新实例"),
            (11, 13, "迁移、处理同名记录和核对"),
        ],
        12,
        "仍然无法启动，按现象排查",
        "旧资料没有核对完整以前，先不要删原来的游戏目录。",
        11,
        "coast-117",
    ),
    Film(
        "下载与安全提示",
        "分清下载内容、安全拦截和附带推广",
        R(3, 6, 25),
        [
            (3, 6, "文件在哪里、后缀怎么看"),
            (3, 10, "辨认安全提示和隔离记录"),
            (3, 14, "逐步比对 SHA-256"),
            (3, 21, "选择解压工具"),
            (3, 24, "区分不同提醒、排查文件消失"),
        ],
        12,
        "遇到其他问题，按现象排查",
        "校验示范使用 3.5.0 便携版。其他文件要使用各自的校验值。",
        3,
        "inlet",
    ),
    Film(
        "遇到问题怎么办",
        "先找最后一次成功的画面",
        R(12, 1, 19),
        [
            (12, 1, "找不到文件或无法解压"),
            (12, 3, "安装中断、模组下载慢"),
            (12, 8, "缺少依赖或网络超时"),
            (12, 12, "打不开、闪退、黑屏"),
            (12, 17, "远景和联机异常"),
        ],
        13,
        "还没解决，留下日志再反馈",
        "不要急着删游戏。先记下出错时间，拍下完整提示。",
        12,
        "inlet",
    ),
    Film(
        "找日志和反馈卡顿",
        "让管理员看懂你遇到的问题",
        R(13, 1, 23),
        [
            (13, 1, "记录问题、找电脑日志"),
            (13, 7, "安卓闪退怎么留日志"),
            (13, 9, "游戏和更新器的记录"),
            (13, 14, "判断卡顿并记录性能"),
            (13, 22, "遮住个人信息再反馈"),
        ],
        0,
        "更多操作可以从总目录查找",
        "先保存出错那一次的记录。发给别人前，检查并遮住敏感信息。",
        13,
        "coast-5",
    ),
]
from lessons import register, byfilm

register(ITEMS, G, T)
for no, film in enumerate(T):
    film.no = no
    film.key = tag(no)
    film.premise = revise(film.key, film.premise)
    film.name = film.key + "-" + film.title
    film.file = OUT / (film.name + ".mp4")
    film.sub = SUB / (film.name + ".zh-CN.srt")
    film.prelude = 960 if no == 0 else 0
    film.intro = 660 if no != 0 else 2200
    film.totalintro = film.prelude + film.intro
    film.intimes = {}
    assert len(film.path) == len(set(film.path))
    now = film.totalintro
    for k in film.path:
        film.intimes[k] = now
        now += G[k[0]][k[1]].frames
    film.finish = now
    film.ends = 606 if no != 0 else 1268
    film.length = now + film.ends
    film.points = [(film.intimes[c, j], name) for c, j, name in film.topics]
    if not no:
        film.points = [
            (960, "从电脑桌面出发"),
            (1498, "安装"),
            (2052, "进服"),
            (2606, "更新和排错"),
            (3160, "分集总目录"),
            (3822, "从哪一集开始"),
        ]
        continue
    assert film.points == sorted(film.points) and len(film.points) == 5


def short(n):
    return stamp(n)[3:]


# Every reference below is local to the individual film. No timecodes from the master.
def scaled(item, no):
    i = copy.deepcopy(item)
    k = (i.ch, i.index)
    if k == (3, 2) and no == 2:
        i.sub[1] = "滚动鼠标滚轮向下看。跳过标准 ZIP，找到带启动器的 Windows 便携版。"
    if k == (3, 2) and no in (3, 4, 5):
        i.sub[1] = "已经有启动器了。向下滚动，找到「标准 ZIP」就可以。"
    if k == (3, 4) and no == 2:
        i.sub[0] = "看卡片标题。第一次装，选带 PCL2 启动器的 Windows 便携版。"
    if k == (4, 21) and no == 2:
        i.sub[1] = "下一步看第 07 集。以后从这个解压目录启动，不用每次重装。"
        i.keys[1] = "接着看第 07 集"
    if k == (6, 1) and no == 6:
        i.sub[1] = "第三个选「标准 ZIP」，保留压缩包。安卓用这三个文件，别下载 Windows 便携版。"
    if k == (11, 8) and no == 10:
        i.sub[1] = "独立更新器和校验文件都不是整合包。不熟悉脚本，可用新实例迁移。"
    if k == (3, 14):
        i.keys = ["便携版示范", "文件要一一对应"]
    if k == (3, 3):
        i.sub[1] = "点「标准 ZIP」这张卡里的「中国线路」。不要再下载下面的便携版。"
    if k == (3, 6) and no == 11:
        i.sub[0] = "在浏览器里打开下载记录。Edge 和 Chrome 可以同时按 Ctrl 和 J。"
    if k == (3, 7) and no == 1:
        i.sub[1] = "右边是下载过的文件。这里拿准备好的 Motiquies 压缩包举例。"
    if k == (4, 1) and no == 1:
        i.sub[0] = "这是演示用的便携包。找到末尾是 PCL2-portable.zip 的文件，右击一次。"
    if k == (4, 2) and no == 1:
        i.sub[1] = "在下载目录里示范一次。确认目标是新文件夹，再点「提取」。"
    if k == (5, 3) and no == 3:
        i.sub[1] = "如果提示不提供下载，保留 ZIP，改看第 04 集。能安装的，取新名字，装好后选它。"
    if k == (4, 13) and no == 3:
        i.sub[0] = "再看已经装好的例子。有 Java 版正版账号，就在启动页点「正版」。"
    if k == (5, 22) and no in (3, 4, 5):
        i.sub[0] = "左下角核对 Motiquies 3.5.0。1.21.1 是游戏本体版本。接着看第 07 集。"
        i.keys[0] = "下一步看第 07 集"
    if k == (10, 14):
        i.keys = ["本地地图能单独用", "想补齐地图时再选"]
    i = byfilm(i, no)
    i.sub = [revise(tag(no), s) for s in i.sub]
    return i


if __name__ == "__main__":
    for film in T:
        print(film.name, short(film.length), " / ".join(short(x[0]) for x in film.points))
    print("all", stamp(sum(f.length for f in T)), TOTAL)
