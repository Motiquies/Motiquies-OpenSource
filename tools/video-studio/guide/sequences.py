"""Intercut source film and explanatory cards for permissions, commands and troubleshooting.
This module draws editorial notes. A device screenshot, if shown, always comes from a capture.
"""

from cinema import *
from takes import M, P, G
import choreography as _motion
from dataclasses import dataclass


@dataclass(frozen=True)
class Insert:
    view: object
    title: str
    label: str
    lines: tuple
    tag: str = "核对方法"
    fraction: float = 0

    def __post_init__(self):
        if isinstance(self.view, str) and "/" not in self.view:
            object.__setattr__(self, "view", P(self.view, self.title))


def A(view, top, main, *lines, tag="对照一下", part=0):
    return Insert(view, top, main, lines, tag, part)


def layout_note(c, i, t, key, duration):
    item = key
    theme = (
        mat.accents[i.ch]
        if item.tag not in ("请留意", "先停一下", "不要发送", "隐私提示")
        else mat.orange
    )
    t0 = _motion.arrive(t, 0.0, 0.49)
    if t0 <= 0.001:
        return
    x = 1240 + 32 * (1 - t0)
    w = 612
    y = 190 + 28 * (1 - t0)
    mat.card(c, x, y, w, 623, 30, white, t0)
    _motion.words(
        c,
        tx,
        t,
        item.title,
        x + 47,
        y + 86,
        37,
        theme,
        "Medium",
        "l",
        505,
        op=t0,
        wait=0.045,
        lift=8,
        dx=8,
    )
    mat.rule(c, x + 47, y + 120, 514, 0xFFE3EDF2, gate(t, 0.06, 0.78), 3)
    mat.rule(c, x + 47, y + 118, 113, theme, gate(t, 0.08, 0.79), 6)
    start = 0.28
    hand(c, item.label, x + 46, y + 229, 62, (t - start) / 0.91, 525, mat.deep, "l", t0, "Bold")
    if item.fraction:
        fill = _motion.action(t, 0.88, 1.94)
        rail = _motion.arrive(t, 0.39, 0.49)
        if rail:
            box(c, x + 49, y + 285, 509 * rail, 31, 15, alpha(mat.pair(theme, white, 0.847), rail))
        if fill:
            box(c, x + 49, y + 285, 509 * item.fraction * fill, 31, 15, theme)
        _motion.words(
            c, tx, t, "给游戏", x + 49, y + 363, 30, theme, "Medium", wait=0.62, op=rail, lift=7
        )
        _motion.words(
            c,
            tx,
            t,
            "留给系统等使用",
            x + 556,
            y + 363,
            29,
            mat.slate,
            "Medium",
            "r",
            292,
            wait=0.70,
            op=rail,
            lift=7,
        )
    n = len(item.lines)
    top = 432 if item.fraction else 331
    room = 131 if item.fraction else 211
    for p, word in enumerate(item.lines):
        q = _motion.arrive(t, 0.66 + 0.18 * p, 0.54)
        iy = y + top + p * min(86, room / max(1, n - 1)) + (1 - q) * 18
        tx(
            c,
            word,
            x + 48,
            iy,
            39 if n < 4 else 35,
            mat.slate if p < n - 1 else theme,
            "Medium",
            "l",
            520,
            q,
        )
    if t > 1.34:
        e = _motion.action(t, 1.38, max(1.50, min(duration * 0.86, 2.35)))
        mat.rule(c, x + 50, y + 583, 121, theme, e, 5.4)


LEFT = (61.0, 146.0, 1137.0, 716.0)


def script_view(pl, src):
    if isinstance(src, tuple):
        f = Frame(pl.groups[src[0]][src[1]])
        r = f.focus[src[2]] if len(src) > 2 and f.marks else None
        return P(f.file, "", r, f.src if f.site else None)
    return src


def annotated(pl, c, fr, notes):
    i = pl.i
    j, tt, dur = where(i, fr)
    t = fr / 60
    note = notes[j]
    v = script_view(pl, note.view)
    scene = movie(pl, v, tt)
    w, h = scene.width(), scene.height()
    full = aspect(w, h, LEFT)
    end = camera(w, h, v.rect, v.lens, LEFT, 2.83)
    if j > 0:
        prev = script_view(pl, notes[j - 1].view)
        if prev.name == v.name:
            full = camera(w, h, prev.rect, prev.lens, LEFT, 2.83)
    elif getattr(i, "fn", "") == "extension" and pl.prev:
        from labfilm import notes as footage_notes

        last = footage_notes.get((pl.prev.ch, pl.prev.index))
        if last and last[-1][0].name == v.name:
            prior = last[-1][0]
            full = camera(w, h, prior.rect, prior.lens, LEFT, 2.83)
    if w < h and v.lens:
        full = blendpose(full, end, 0.85)
    q = herm((tt - 0.23) / min(1.71, 0.39 * dur))
    p = blendpose(full, end, q)
    mat.bed(c, i.ch, t)
    picture(c, scene, p, w, h, LEFT)
    if v.rect:
        # F8 has another unrelated toggle between the two controls for translation.
        boxes = [v.rect]
        if (i.ch, i.index, j) == (9, 14, 0):
            boxes = [(416, 307, 1074, 70), (416, 463, 1074, 70)]
        for r0 in boxes:
            r = place(p, r0)
            begin = max(0.91, getattr(v, "appear", 0.0))
            if inside(r, LEFT):
                atom(
                    c,
                    *r,
                    tt - begin,
                    gate(tt, begin, begin + 0.46) * gate(dur - tt, 0.045, 0.33),
                    0xFF009D94,
                )
    layout_note(c, i, tt, note, dur)
    label = i.keys[min(j, len(i.keys) - 1)]
    mat.head(
        c,
        i,
        i.heading,
        label if label != note.label else v.title,
        i.role,
        note.tag,
        t,
        0,
        t * 60 / i.frames,
    )


def pg(name, rect=None, view=None):
    return P("stills/shot-" + name + ".png", "", rect, view)


def gear(r, lens):
    return pg("02-12", r, lens)


def story(pl, c, fr):
    k = pl.k
    if k in ANNOTATIONS:
        return annotated(pl, c, fr, ANNOTATIONS[k])
    if k in MOVES:
        return roam(pl, c, fr, MOVES[k])
    raise KeyError(k)


ANNOTATIONS = {
    (2, 6): [
        A(
            M(
                "system",
                13.01,
                16.41,
                "这台电脑有 8 GB 内存",
                (338, 310, 210, 30),
                (283, 184, 568, 270),
            ),
            "独显电脑 · 低画质试跑",
            "整机 8 GB",
            "游戏先给 4096 MB",
            "720p · 视距 6 区块",
            tag="起步参考",
            part=0.50,
        ),
        A(
            gear((30, 233, 904, 315), (0, 154, 1034, 484)),
            "核显会占用系统内存",
            "建议 12 GB 起",
            "先关掉不用的应用",
            "远景和光影先关",
            "进服后再看是否流畅",
            tag="起步参考",
        ),
    ],
    (2, 7): [
        A(
            gear((973, 228, 903, 314), (915, 159, 999, 472)),
            "整机 16 GB · 分配示例",
            "游戏 6 GB",
            "6 × 1024 = 6144 MB",
            "其余约 10 GB 留给系统",
            tag="起步参考",
            part=0.375,
        ),
        A(
            P("memory", "PCL2 内存分配", (674, 389, 692, 192), (598, 312, 795, 338)),
            "游戏和系统共用内存",
            "先试自动分配",
            "设置值因电脑而异",
            "不要把滑块拉满",
            "调整前记下原值",
            tag="请留意",
        ),
    ],
    (2, 10): [
        A(
            gear((32, 588, 901, 286), (0, 495, 1014, 454)),
            "安卓 · 关于手机",
            "看运行内存",
            "在设置里搜索「内存」",
            "只看物理内存",
            "扩展的部分不计入",
            tag="检查设备",
        ),
        A(
            gear((974, 588, 899, 288), (891, 491, 1021, 461)),
            "安卓 · 存储",
            "留出 10 GB",
            "在设置里搜索「存储」",
            "核对剩余可用空间",
            "下载和解压都要空间",
            tag="检查设备",
        ),
    ],
    (2, 11): [
        A(
            P("mobile-memfinal", "Zalith 的内存分配", (1242, 604, 236, 76), (526, 445, 1074, 320)),
            "64 位安卓 · 8 GB 示例",
            "游戏先给 4 GB",
            "在启动器填 4096 MB",
            "真机可随情况调整",
            tag="起步参考",
            part=0.50,
        ),
        A(
            pg("06-01", (45, 157, 337, 68), (0, 46, 507, 295)),
            "查厂商公布的机型参数",
            "arm64-v8a",
            "确认是 64 位安卓系统",
            "不确定就提供机型",
            "不用发序列号和 IMEI",
            tag="请留意",
        ),
    ],
    (3, 24): [
        A(
            M("start", 1.18, 6.79, "便携版示范", (180, 176, 180, 31), (122, 63, 641, 404)),
            "运行前",
            "认文件",
            "保留完整的文件后缀",
            "核对是不是自己要运行的",
            "Start-Motiquies.cmd",
            tag="文件类型",
        ),
        A(
            M("start", 6.79, 13.95, "核对 Windows 提示", None, (661, 266, 568, 464)),
            "Windows 安全警告",
            "核对后可运行",
            "来源、路径和校验值都正确",
            "仅提示「未知发布者」",
            "没有威胁告警，再点运行",
            tag="请留意",
        ),
        A(
            M("start", 13.95, 19.05, "这里是系统安全提示", None, (661, 266, 568, 464)),
            "遇到其他弹窗",
            "先看谁发的",
            "推广服务可以跳过",
            "威胁告警要停下核对",
            "别按广告提示关闭防护",
            tag="请留意",
        ),
    ],
    (3, 25): [
        A(
            M("folders", 16.31, 19.16, "", (176, 150, 194, 65), (72, 30, 711, 289)),
            "这是文件齐全时的样子",
            "原来的文件呢",
            "先别反复解压或重试",
            "记下时间和文件名",
            "看清哪款软件发出提示",
            tag="先停一下",
        ),
        A(
            P("footage/protection.png", "", (352, 382, 110, 25), (264, 83, 521, 412)),
            "图中是 Windows 安全中心",
            "查处理记录",
            "系统防护查保护历史",
            "其他安全软件查隔离区",
            "以实际发出提示的为准",
            tag="核查位置",
        ),
        A(
            P("footage/history.png", "", (339, 113, 260, 72), (277, 32, 617, 362)),
            "本例没有近期记录",
            "若查到记录",
            "核对时间、路径和名称",
            "截图前遮住私人信息",
            "保留隔离，找管理员核实",
            tag="请留意",
        ),
    ],
    (4, 10): [
        A(
            (4, 9),
            "安装中断后再次询问",
            "先取消",
            "查看旧实例能否启动",
            "有存档先备份",
            "不要反复新建同名游戏",
            tag="先停一下",
        ),
        A(
            M("start", 1.25, 6.16, "", (171, 176, 159, 27), (80, 25, 571, 298)),
            "退出启动器，再开新脚本",
            "patch/recovery",
            "这是便携版的恢复目录",
            "仅适用于支持修复的脚本",
            "移入后先核对资料",
            tag="恢复位置",
        ),
        A(
            (11, 12, 0),
            "旧包缺少修复功能",
            "另建一个实例",
            "原文件夹保持原样",
            "新版解压到另一个目录",
            "进主菜单再迁移资料",
            tag="保留原件",
        ),
    ],
}
MOVES = {}

OLD_TITLE = P("neo4", "", (534, 697, 129, 20), (528, 539, 582, 237))
OLD_INST = P("instance", "", (715, 641, 142, 37), (648, 542, 699, 237))
UPDT = pg("10-01", (810, 1002, 300, 60), (413, 738, 1115, 342))
ANNOTATIONS.update(
    {
        (11, 6): [
            A(
                P("neo4", "", (534, 697, 129, 20), (527, 585, 644, 196)),
                "中间版本因起点而异",
                "可能经过",
                "RC3 至 RC4C 或 3.4.0",
                "可能先到 3.4.1",
                "也可能见到 3.4.4",
                tag="升级途中",
            ),
            A(
                OLD_TITLE,
                "每次以主菜单为准",
                "目标 3.5.0",
                "正常退出，再启动原实例",
                "新安装可直接到这一步",
                "核对键位和个人设置",
                tag="版本核对",
            ),
        ],
        (11, 7): [
            A(
                UPDT,
                "版本一直没变或升级失败",
                "先停下来",
                "拍下版本、开关和报错",
                "不要连开多个游戏",
                "继续保留旧实例",
                tag="先停一下",
            ),
            A(
                OLD_INST,
                "保留更新记录",
                ".motiquies-update",
                "就在实例目录里",
                "开头有一个点",
                "别清空，别强制覆盖",
                tag="留给排查",
            ),
        ],
        (11, 9): [
            A(
                pg("11-08", (66, 275, 648, 46), (30, 139, 1047, 282)),
                "官网 / 手动恢复",
                "仅运行检查",
                "用说明里的原命令",
                "引号换成英文双引号",
                "填入自己的实例完整路径",
                tag="先检查",
            ),
            A(
                pg("11-08", (581, 320, 112, 43), (235, 210, 827, 263)),
                "确认路径、备份及检查结果",
                "再加 -Apply",
                "只给符合条件的旧实例",
                "系统阻止就停下",
                "看不懂时找管理员",
                tag="请留意",
            ),
        ],
        (11, 11): [
            A(
                M("webnav", 5.19, 8.45, "", (312, 270, 366, 111), (247, 220, 877, 383), "", 6.3),
                "换设备或安装位置",
                "另装完整包",
                "RC2 及更早的版本",
                "或安卓遇到回退保护",
                "旧文件夹别动",
                tag="另装一份",
            ),
            A(
                OLD_TITLE,
                "从新实例读入旧资料",
                "3.5.0 主菜单",
                "确认新游戏能正常打开",
                "选项里找数据迁移",
                "保留一份原始资料",
                tag="进入迁移",
            ),
        ],
    }
)

ANNOTATIONS.update(
    {
        (5, 19): [
            A(
                P("hmdownload", "", (775, 489, 468, 141), (644, 335, 632, 409)),
                "仅在提示手动补文件时",
                "按提示找原件",
                "先记住文件名和版本",
                "打开启动器给的链接",
                "用作者提供的原文件",
                tag="下载过程示例",
            ),
            A(
                P("instance", "", (1036, 640, 140, 38), (656, 522, 679, 244)),
                "先看启动器指定的位置",
                "不要改名",
                "不要直接丢进别的实例",
                "如果明确要求放入 mods",
                "图示是 PCL2 的入口",
                tag="目录示例",
            ),
        ],
        (5, 22): [
            A(
                OLD_TITLE,
                "以游戏里显示的版本为准",
                "3.5.0",
                "别只看启动器的名称",
                "已进入主菜单",
                "接着看「选择线路」",
                tag="确认完成",
            ),
            A(
                P("testing", "", (544, 653, 271, 66), (510, 378, 436, 467)),
                "下次直接从启动器进入",
                "无需再导入",
                "选原来的实例和玩家名",
                "再点「启动游戏」",
                tag="PCL2 示例",
            ),
        ],
    }
)


def installbutton(box, community=False):
    return pg("06-01", box, (8, 83, 1130, 267 if community else 207))


APP1 = (46, 160, 347, 67)
APP2 = (424, 160, 343, 67)
STANDARD = (798, 160, 170, 67)
ANNOTATIONS.update(
    {
        (6, 2): [
            A(
                installbutton((46, 159, 721, 68)),
                "先装在手机上的两个应用",
                "两份 APK",
                "Zalith Launcher 2",
                "Motiquies Krypton 1.0",
                "先装启动器，再装渲染器",
                tag="先安装",
            ),
            A(
                installbutton(STANDARD),
                "只交给启动器打开",
                "一个标准 ZIP",
                "文件名里带 CurseForge",
                "下载后别解压",
                "稍后用「导入整合包」",
                tag="后导入",
            ),
        ],
        (6, 3): [
            A(
                P("mobile-picker", "文件管理器示例", (32, 16, 173, 89), (0, 0, 1001, 504)),
                "文件管理 / 下载",
                "Download",
                "这里只示范目录位置",
                "不同手机列表会不一样",
                "也可在浏览器看下载记录",
                tag="目录示例",
            ),
            A(
                installbutton(APP1),
                "先装第一个下载项",
                "Zalith 2",
                "确认文件名带 Zalith",
                "常见 64 位手机选 ARM64",
                "核对无误再点 APK",
                tag="看文件名",
            ),
        ],
        (6, 4): [
            A(
                installbutton((46, 269, 352, 64), True),
                "若手机阻止安装",
                "先核对来源",
                "从官网进入作者页面",
                "认准自己下载的 APK",
                "不明文件就取消",
                tag="请留意",
            ),
            A(
                installbutton((46, 158, 718, 68), True),
                "不同系统的提示会有差别",
                "只临时允许",
                "仅限正在开文件的应用",
                "遇到威胁就先停止",
                "安全扫描保持开启",
                tag="权限说明",
            ),
        ],
        (6, 5): [
            A(
                installbutton(APP2),
                "回到同一个下载目录",
                "装第二个 APK",
                "选 Motiquies Krypton",
                "安装完点「完成」",
                "桌面没有新图标也正常",
                tag="渲染器",
            ),
            A(
                P("mobile-renderer", "", (164, 369, 327, 78), (117, 259, 718, 337)),
                "安装完成后",
                "打开 Zalith 2",
                "先收回临时安装权限",
                "图中是稍后要选的渲染器",
                "现在先完成首次初始化",
                tag="后续位置",
            ),
        ],
    }
)

# Reconnect and verification. Use the actual launcher, login prompts and line selector.
PICKUSER = M("player", 15.93, 19.41, "玩家名", (541, 527, 270, 43), (486, 300, 605, 381))
LOGIN_PRE = P("premium", "正版登录", (598, 327, 65, 38), (480, 300, 661, 388))
BINDING = pg("08-01", (640, 426, 322, 78), (350, 330, 829, 355))
REGISTER = pg("08-10", (3, 25, 583, 40))
LOGIN = pg("08-12", (3, 25, 497, 22))
DIRECTIONS = pg("07-06", (121, 423, 932, 239), (41, 323, 1132, 410))
REENTER = pg("07-06", (110, 663, 252, 65), (32, 511, 929, 344))
ANNOTATIONS.update(
    {
        (7, 2): [
            A(
                pg("07-01", (989, 310, 888, 380), (892, 185, 1028, 596)),
                "第一次加 QQ 群",
                "先到门户群",
                "读群公告，打开问卷",
                "按提示填写并提交",
                "游玩信息可以选填",
                tag="入群顺序",
            ),
            A(
                pg("08-01", (526, 361, 560, 47), (315, 255, 908, 425)),
                "入群后再看游戏提示",
                "绑定在正式群",
                "确认群名和群公告",
                "只发游戏给的绑定指令",
                "密码留在游戏里",
                tag="请留意",
            ),
        ],
        (7, 3): [
            A(
                PICKUSER,
                "本次演示用离线账号",
                "DemoPilot",
                "这是玩家名",
                "Motiquies 3.5.0 是实例名",
                "群昵称也可能不同",
                tag="核对名字",
            ),
            A(
                M("player", 18.37, 20.86, "玩家名", (542, 527, 268, 41), (504, 320, 565, 460)),
                "离线账号也要联网进服",
                "记住原名",
                "包括大小写、下划线",
                "下次登录照原样填写",
                "换名字可能找不到进度",
                tag="请留意",
            ),
        ],
        (7, 9): [
            A(
                DIRECTIONS,
                "刚才那条线路超时",
                "先换一条试试",
                "回到列表，选另一行",
                "再点「加入服务器」",
                "全都超时再查维护公告",
                tag="连接超时",
            ),
            A(
                BINDING,
                "如果已经看到这条指令",
                "线路能连通",
                "保留当前画面",
                "准备好 QQ 或 Discord",
                "接下来绑定群账号",
                tag="示例验证码",
            ),
        ],
        (8, 14): [
            A(
                LOGIN_PRE,
                "正版验证自动通过",
                "能走动就已登录",
                "群绑定只确认账号归属",
                "本服密码要单独设置",
                "没收到提示也可能未设密",
                tag="正版账号",
            ),
            A(
                REGISTER,
                "确实没设置本服密码",
                "用正版进服",
                "先确认是自己的玩家名",
                "在游戏聊天框内注册",
                "给本服设一个独立密码",
                tag="仅首次设置",
            ),
        ],
        (8, 15): [
            A(
                LOGIN,
                "临时无法完成正版验证",
                "已经设过密码",
                "用原玩家名离线连接",
                "看到登录提示再输密码",
                "仅在游戏中输入",
                tag="离线登录",
            ),
            A(
                LOGIN_PRE,
                "从没设过本服密码",
                "仍需正版验证",
                "检查网络和微软登录状态",
                "等正版服务恢复后再试",
                "请勿分享凭据",
                tag="请留意",
            ),
        ],
        (8, 17): [
            A(
                PICKUSER,
                "绑定成功后仍要求绑定",
                "先核对玩家名",
                "看启动器选中的账号",
                "对照机器人回复的名字",
                "用相同玩家名再连接",
                tag="重复提示",
            ),
            A(
                DIRECTIONS,
                "发给管理员的情况说明",
                "时间、线路、名字",
                "再附上完整报错内容",
                "遮住验证码和账号隐私",
                "不要提供密码",
                tag="隐私提示",
            ),
        ],
    }
)


# Registration takes place inside Minecraft, never in the community or the launcher.
def playview(name, begin, end):
    from takes import Take

    return Take("footage/" + name + ".mp4", begin, end, "游戏实录", None, None)


ANNOTATIONS.update(
    {
        (8, 8): [
            A(
                pg("08-10"),
                "看聊天栏左下角的提示",
                "先读再输入",
                "请注册 → /register",
                "欢迎回来 → /login",
                "两条命令只用到一条",
                tag="游戏内操作",
            ),
            A(
                pg("08-09"),
                "先关直播和录屏",
                "电脑轻按 T",
                "图中是安卓的触控键",
                "先点 T，再点「输入法」",
                "输入前确认在游戏里",
                tag="隐私提示",
            ),
        ],
        (8, 16): [
            A(
                playview("coast-5", 0.1, 7.93),
                "登录后试走几步",
                "可以自由走动",
                "注册或登录提示消失",
                "电脑轻按 W 再松开",
                "手机用左侧的方向键",
                tag="游戏实录",
            ),
            A(
                playview("coast-5", 7.93, 16.22),
                "未完成验证时",
                "超时就重连",
                "用刚才的玩家名进入",
                "忘记密码按群公告求助",
                "不要公开密码",
                tag="遇到问题",
            ),
        ],
    }
)

from field_walk import configure as setup_walk

setup_walk(A, P, pg, playview, ANNOTATIONS)
