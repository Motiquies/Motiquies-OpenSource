"""The lens follows the UI itself. Identical desktops share a single set of coordinates."""

from caption import *
import workbench as deskart
from focus_map import CLOSED, AFTER, CHANGES, GUIDE_INSETS, gettrack
from second_look import trace_hint, notes as guide_notes
import json

positions = json.loads((ROOT / "footage/positions.json").read_text("utf8"))
# Exact 1:1 patches recovered from the captured device. Coordinates are in the original raster.
for _n, (_stem, _x, _y, _w, _h) in {
    10: ("picker", 9, 658, 1382, 126),
    14: ("updated", 1110, 666, 483, 134),
    17: ("newnames", 154, 636, 564, 77),
    18: ("sfpew", 122, 339, 1478, 461),
    19: ("sfdisabled", 128, 342, 1470, 238),
    22: ("memon", 114, 507, 1470, 248),
}.items():
    positions["stills/shot-06-%02d.png" % _n] = (
        "surround/mobile-" + _stem + ".png",
        _x,
        _y,
        _w,
        _h,
    )
CLOSED[(6, 18)] = "surround/mobile-renderer.png"


class Frame:
    def __init__(self, i):
        self.item = i
        self.key = (i.ch, i.index)
        self.name = i.file
        self.desk = self.name in deskart.WINDOW
        self.file, *src = deskart.WINDOW.get(
            self.name, positions.get(self.name, (self.name, *i.crop))
        )
        self.src = tuple(src)
        self.width = loadpic(self.file).width()
        self.height = loadpic(self.file).height()
        self.phone = (
            i.style in ("and", "tab")
            or self.key in ((11, 14), (13, 7))
            or i.ch == 6
            and i.index != 1
        )
        self.site = self.file == "footage/download.png"
        self.scroll = self.site and self.key in [(3, 3), (3, 4), (3, 5)]
        self.hand = self.phone and self.src[2] / self.src[3] < 2.3 and self.src[2] > 1200
        self.win = self.file.startswith("footage/") and not (
            self.file.endswith("join.png") or self.site
        )
        self.dark = self.key in {
            (4, 5),
            (3, 16),
            (3, 18),
            (3, 19),
            (6, 26),
            (6, 27),
            (8, 10),
            (8, 12),
            (9, 4),
            (9, 5),
            (9, 6),
            (9, 7),
            (9, 8),
            (6, 28),
            (11, 14),
            (11, 15),
            (11, 16),
            (11, 17),
        }
        self.x, self.y, self.w, self.h = self.src
        self.marks, self.ticks, self.lines = gettrack(i)
        if tuple(i.crop[2:]) != (self.w, self.h):
            raise ValueError((self.key, "mismatched footage dimensions", i.crop, self.src))
        self.focus = [
            (self.x + b.left, self.y + b.top, b.right - b.left, b.bottom - b.top)
            for b in self.marks
        ]
        self.active = any(b.action != "read" for b in self.marks)
        self.limit = (1710, 796) if self.hand else (1836, 872)
        self.fit = min(self.limit[0] / self.w, self.limit[1] / self.h, 3.95)
        if self.key == (3, 17):
            self.fit = 1.52
        self.start = (
            self.fit,
            960 - self.fit * (self.x + self.w * 0.5),
            464 - self.fit * (self.y + self.h * 0.5),
        )
        if self.file.startswith("footage/"):
            self.start = fitcenter(self, (self.fit, self.start[1], self.start[2]))
        self.length = i.frames / 60

    def fitpoint(self, r, fine=0):
        x, y, w, h = r
        cx = x + w * 0.5
        cy = y + h * 0.5
        s0 = self.fit
        zoom = 1.33 if self.hand else (1.22 if self.phone else 1.46)
        if self.win:
            zoom = 1.5 if min(self.w, self.h) > 220 else 1.17
        if self.site:
            zoom = 1.36
        if self.key in [(1, 4), (2, 3), (3, 16), (3, 18), (3, 19)]:
            zoom = 1.11
        if self.key in [(3, 2), (2, 2), (2, 12)]:
            zoom = 1.7
        if self.hand and max(w, h) < 510:
            zoom = 1.78
        if self.site and max(w, h) < 510:
            zoom = 1.89
        if self.key == (8, 1):
            zoom = 1.82
        gain = max(1, min(zoom, 4.7 / self.fit, 1540 / (w * s0), 660 / (h * s0)))
        s = min(s0 * mix(1, gain, 0.8 + 0.2 * fine), 1680 / w, 710 / h)
        # Wide lists need space for their label below.
        if w * s > 1070 and h * s >= 494:
            s = min(s, 565 / h)
        right = bool(cx < self.x + self.w * 0.54)
        # Hold the target still while the projected text lands.
        tx = 608 if right else 1312
        if w * s > 708:
            tx = 960 + (tx - 960) * max(0, (1220 - w * s) / 535)
        ty = 353 if cy < self.y + self.h * 0.57 else 550
        if h * s > 290:
            ty = 448
        if w * s > 1070 and h * s >= 494:
            ty = 331
        X = tx - cx * s
        Y = ty - cy * s
        x0 = (170 if self.hand else 128) if not self.file.startswith("footage/") else 24
        if self.width * s > W - 2 * x0:
            X = max(W - x0 - self.width * s, min(x0, X))
        else:
            X = mix(X, 960 - self.width * s / 2, 0.74)
        if self.height * s >= 846:
            Y = max(899 - self.height * s, min(26, Y))
        else:
            Y = mix(Y, 434 - self.height * s * 0.5, 0.78)
        # Keep inspection rectangles clear of the fixed subtitle lane.
        X = min(max(X, 58 - x * s), 1862 - (x + w) * s)
        Y = min(max(Y, 46 - y * s), 861 - (y + h) * s)
        if w * s > 1070 and h * s >= 494:
            Y = min(Y, 623 - (y + h) * s)
        return s, X, Y

    def lens(self, t, prior=None):
        k = sum(t >= t0 for t0 in self.ticks[1:-1])
        begin, stop = self.ticks[k : k + 2]
        j = t - begin
        if self.desk:
            return deskart.detail(self, t, k), k
        is_scroll = self.scroll and prior is not None and prior.file == self.file
        if self.focus:
            dest = self.fitpoint(
                self.focus[k],
                gate(
                    j,
                    1.6,
                    max(3, (stop - begin) * 0.81)
                    if self.key in guide_notes
                    else min(6, stop - begin),
                ),
            )
            if k == 0:
                origin = self.start
                if prior and prior.file == self.file:
                    # Fixed offsets are physical scroll positions from our browser capture.
                    if self.scroll and self.key != (3, 5):
                        origin = prior.end()
                        bend = gate(t, 0, 1.72)
                        z = blendpose(origin, self.start, bend)
                        return blendpose(z, dest, gate(t, 1.99, 3.31)), k
                    origin = prior.end()
                ramp = gate(j, 0.61 if not is_scroll else 0.03, 2.27 if not is_scroll else 1.18)
            else:
                origin = self.fitpoint(self.focus[k - 1], 1)
                ramp = gate(j, 0, 1.12)
            return blendpose(origin, dest, ramp), k
        mx, my = self.x + self.w * 0.5, self.y + self.h * 0.5
        return zoom(self.start, 1 + 0.062 * gate(t, 0.1, self.length * 0.93), 960, 480), 0

    def end(self):
        if self.focus:
            return self.fitpoint(self.focus[-1], 1)
        return zoom(self.start, 1.062, 960, 480)


def fitcenter(f, p):
    s, x, y = p
    x = min(max(x, 1920 - s * f.width), 0) if s * f.width >= 1920 else 960 - s * f.width / 2
    y = min(max(y, 905 - s * f.height), 0) if s * f.height >= 905 else 460 - s * f.height / 2
    return s, x, y


def blendpose(a, b, q):
    return tuple(mix(x, y, q) for x, y in zip(a, b))


def zoom(p, k, fx, fy):
    return p[0] * k, fx + (p[1] - fx) * k, fy + (p[2] - fy) * k


def place(p, r):
    s, x, y = p
    return x + s * r[0], y + s * r[1], s * r[2], s * r[3]


def pin(r, fx=0.5, fy=0.5):
    x, y, w, h = r
    return x + fx * w, y + fy * h


# POSITIONING
@lru_cache(2)
def worldback():
    b, s, c = surface()
    studio_sky(c)
    # Keep the line world visible on the margins without contrasting with an active control.
    box(c, 0, 0, 1920, 1080, 0, alpha(white, 0.545))
    return s.makeImageSnapshot()


def background(c):
    pic(c, worldback(), 0, 0, W, H)


def pointer_move(a, b, q):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    u = herm(q)
    return mix(a[0], b[0], u) + min(d * 0.09, 62) * math.sin(u * pi), mix(a[1], b[1], u) - min(
        d * 0.12, 80
    ) * math.sin(u * pi)


def keep(v, a, b):
    return max(a, min(b, v))


@lru_cache(120)
def thin_text(name):
    return re.sub("[「」]", "", name).strip()


def annotation_pos(r, preferred=666):
    x, y, w, h = r
    cx = x + w * 0.5
    cy = y + h * 0.5
    left = x - 52
    right = W - (x + w) - 52
    top = y - 66
    bot = 857 - (y + h)
    side = (
        max(left, right) > preferred + 75
        or max(left, right) > max(top, bot) * 1.9
        and max(left, right) > 547
    )
    if side:
        a = right > left
        mw = min(preferred, max(left, right) - 84)
        xx = keep((x + w + W) / 2 if a else x / 2, 110 + mw * 0.5, 1810 - mw * 0.5)
        yy = keep(cy + (145 if cy < 420 else -152), 166, 704)
        return (x + w + 5 if a else x - 5, cy), (xx, yy), mw
    yy = max(139, y - 179) if top > bot else min(y + h + 169, 741)
    xx = keep(cx + (131 if cx < 1010 else -125), preferred * 0.5 + 97, 1823 - preferred * 0.5)
    return (keep(cx, 97, 1823), y - 6 if top > bot else y + h + 6), (xx, yy), preferred


def atom(c, x, y, w, h, start, opacity, accent, kind="flat"):
    # Geometry includes the native boundary. No large fixed expansion over adjacent rows.
    if start <= 0 or opacity <= 0.002:
        return
    from choreography import action, arrive

    show = arrive(start, 0, 0.37)
    # High contrast closed ring. Keep its inner boundary outside small labels.
    border = min(5.6, max(3.4,h*.16))
    pad = border*.65
    x,y,w,h = x-pad,y-pad,w+2*pad,h+2*pad
    j = min(25, w * 0.28, h * 0.38)
    col = alpha(accent, opacity)
    radius = min(11, max(2, h * 0.14))
    box(
        c,
        x,
        y,
        w,
        h,
        radius,
        alpha(accent, 0.026 * opacity),
        alpha(white, 0.97 * opacity),
        border+5.3,
        show,
    )
    box(c, x, y, w, h, radius, None, alpha(accent, opacity), border, show)
    for i in (-1, 1):
        for k in (-1, 1):
            tx = x + (w if i > 0 else 0)
            ty = y + (h if k > 0 else 0)
            q = j * 0.39
            curve(
                c,
                [(tx - j * i, ty), (tx - i * q, ty), (tx, ty, tx, ty - k * q), (tx, ty - k * j)],
                col,
                4.25,
                show,
            )
    bridge = (start - 0.05) / 1.02
    if 0 < bridge < 1:
        line(
            c,
            (x + w * action(bridge, 0.24, 1), y + h),
            (x + w * action(bridge, 0.02, 0.78), y + h),
            alpha(0xFFFEB841, 0.97 * opacity),
            4,
        )


def spotlight(c, r, opacity):
    if opacity <= 0.002:
        return
    c.save()
    c.clipRect(R(*r), sk.ClipOp.kDifference, True)
    box(c, 0, 0, W, 912, 0, alpha(0xFF0A1E35, opacity * 0.20))
    c.restore()


# exact corners


def screen(c, frame, p, t=0):
    s, x, y = p
    w, h = s * frame.width, s * frame.height
    if frame.hand:
        # same angled ink rim pulled out to a full-width working phone
        v = s * 0.8 + 0.4
        box(c, x - 39, y - 24, w + 78, h + 53, 55, 0xFFB4CFEB, charcoal, 3.84)
        box(c, x - 35, y - 23, w + 70, h + 47, 52, white, navy, 2.7)
        box(c, x - 9, y - 9, w + 18, h + 18, 31, navy)
        if -20 < x < 1800 and y + h * 0.5 < 922:
            dot(c, x - 22, y + h * 0.5, 7, charcoal)
        c.save()
        c.clipRRect(sk.RRect.MakeRectXY(R(x, y, w, h), 21, 21), True)
        # A pop-up must not appear before the tap that opens it.
        pic(c, frame.file, x, y, w, h)
        room_action(c, frame, p, t)
        c.restore()
    else:
        if w < W - 3 or h < 934:
            # The real application fills the view. Paper edges are used only when the entire window fits.
            if h < 596 or w < 1715:
                shade(c, x + w * 0.5, y + h + 15, w * 0.59, 53, 0.12)
            box(c, x - 4, y - 4, w + 8, h + 8, 3, white, alpha(dry, 0.33), 2.6)
        pic(c, frame.file, x, y, w, h)
        room_action(c, frame, p, t)


def subcue(i, k, j, n):
    # Left and right labels from the recorded demo, not invented menu text.
    key = (i.ch, i.index)
    if key in custom:
        seq = custom[key]
        return seq[min(k, len(seq) - 1)]
    if n > 1:
        a = i.keys[min(k, len(i.keys) - 1)]
        b = ""
    else:
        a = i.keys[0]
        b = i.keys[1] if len(i.keys) > 1 else ""
    return a, b


custom = {
    (1, 4): [("整合包", "Motiquies 3.5.0"), ("游戏本体", "Minecraft 1.21.1")],
    (2, 2): [("系统", "再找「关于」")],
    (2, 3): [("整台电脑的内存", "这里有 8.00 GB")],
    (2, 4): [("系统类型", "看清 64 位")],
    (2, 9): [("本地磁盘", "看要安装的盘"), ("可用 51.2 GB", "预留空间给系统")],
    (2, 12): [("最低与推荐配置", "官网按设备分开列出")],
    (3, 2): [("版本号", "这里是 3.5.0"), ("查看客户端下载", "向下翻也可以")],
    (3, 3): [("标准 ZIP", "已有启动器或安卓"), ("中国线路", "这个文件保留 ZIP")],
    (3, 4): [("PCL2 便携版", "Windows 电脑"), ("中国线路", "下载后全部解压")],
    (3, 5): [("GitHub 备用", "下载中断时换线路"), ("下载校验文件", "用来核对完整性")],
    (3, 7): [("下载", "在文件夹左栏找"), ("核对文件名", "开头是 Motiquies")],
    (3, 8): [("查看", ""), ("文件扩展名", "勾选后就能看到")],
    (3, 9): [("看结尾的 .zip", "还在下载就等一下")],
    (3, 12): [("病毒和威胁防护", "Windows 安全中心"), ("保护历史记录", "核对提示的时间和文件名")],
    (3, 13): [("无最近操作", "记录为空也要核实来源")],
    (3, 15): [("输入 powershell", "Win + R 打开运行"), ("确定", "普通权限就够了")],
    (3, 16): [("保留命令里的空格", "路径等一下再粘贴")],
    (3, 17): [("按住 Shift", "右击压缩包"), ("复制文件地址", "也可能叫「复制为路径」")],
    (3, 18): [("粘贴文件路径", "保持双引号，按回车")],
    (3, 20): [("官网给出的 SHA-256", "对照全部 64 位"), ("文件名也要一致", "不一致就停止使用")],
    (3, 21): [("右击原来的 ZIP", "先关掉推广窗口"), ("打开方式", "")],
    (3, 22): [("文件资源管理器", "Windows 自带"), ("确定", "")],
    (3, 23): [("搜索此列表", "只处理自己认识的程序")],
    (3, 24): [
        ("360 安全卫士", "认准窗口来源"),
        ("可选推荐", "装游戏不需要这些服务"),
        ("跳过这些按钮", "回到游戏文件夹"),
    ],
    (3, 25): [
        ("这次没有检出", "结果只针对这次扫描"),
        ("遇到告警先查详情", "不要自行还原被隔离的文件"),
    ],
    (4, 1): [("右击便携版 ZIP", ""), ("全部解压缩", "有些系统叫「全部提取」")],
    (4, 2): [("选择新位置", "单独放一份游戏"), ("提取", "")],
    (4, 3): [("上面带拉链", "这是下载的 ZIP"), ("下面的普通文件夹", "双击打开")],
    (4, 4): [("modpack.zip", "留给启动器"), ("Start-Motiquies.cmd", "双击运行")],
    (4, 5): [("这是脚本窗口", "等 PCL2 打开")],
    (4, 6): [("先阅读协议", ""), ("愿意使用再点同意", "")],
    (4, 7): [("任务管理", "点右下角的蓝色图标")],
    (4, 8): [("总进度", "这里还在下载"), ("剩余文件", "数字还在变就继续等")],
    (4, 9): [("找到失败原因", "示例中获取下载信息失败")],
    (4, 11): [("Motiquies 3.5.0", "看启动按钮下面"), ("版本选择", "显示的版本不对时再点")],
    (4, 13): [("正版", "微软账号"), ("添加新账号", "只在微软页面授权")],
    (4, 14): [("离线", ""), ("先切到英文输入", "输入自己的玩家名")],
    (4, 15): [("确认玩家名", "注意大小写"), ("启动游戏", "")],
    (4, 18): [("自动配置或自定义", ""), ("已用内存和游戏分配", "给系统留空间")],
    (4, 19): [("正在加载模组", "不用再次启动")],
    (4, 21): [("安装完成", "核对左下角版本号"), ("加入服务器", "接着看「选择线路」")],
    (5, 2): [("先认清当前版本", "这里显示的是实例名"), ("版本选择", "点左下角的按钮")],
    (5, 4): [("下载", "在 HMCL 左边")],
    (5, 6): [("整合包", "左侧"), ("安装整合包", "右上角")],
    (5, 10): [("左上角登录", ""), ("启动游戏", "核对版本号")],
    (5, 11): [("简体中文", "语言列表"), ("下一个", "继续向导")],
    (5, 12): [("添加微软账号", "可以稍后登录"), ("完成", "英文界面显示 Finish")],
    (5, 16): [("Name", "新实例的名字"), ("核对 ZIP 路径", "选下载好的标准包"), ("OK", "确认导入")],
    (6, 1): [
        ("启动器 APK", "Zalith Launcher 2"),
        ("渲染器 APK", "Motiquies Krypton"),
        ("标准 ZIP", "已有这个版本就不用重下"),
    ],
    (6, 6): [("Internal-21", "对应 Java 21"), ("同意并安装", "读完条款再决定")],
    (6, 9): [("导入", "进入系统文件列表"), ("找到「下载」", "左上角可切换文件夹")],
    (6, 10): [("选标准 ZIP", "文件名里有 CurseForge")],
    (6, 11): [("实例名称", "和玩家名分开"), ("确认", "")],
    (6, 16): [("展开渲染器", "点这行最右边的小箭头")],
    (6, 18): [("SFPEW 右边的齿轮", ""), ("禁用", "点菜单最后一项")],
    (6, 19): [("渲染器", "核对完整名称"), ("SFPEW", "确认已禁用")],
    (6, 20): [("游戏 Java 环境", ""), ("Internal-21", "")],
    (6, 22): [("点击内存数字", "记下原值")],
    (6, 23): [("只输入 4096", "八 GB 手机的示例"), ("确认", "内存别拉满")],
    (6, 24): [("检查 Java 和内存", ""), ("回到主页", "左上角的小房子")],
    (6, 25): [("核对账号", ""), ("核对游戏版本", ""), ("启动游戏", "蓝色按钮")],
    (6, 29): [
        ("把箭头移到按钮上", "触控板模式"),
        ("按屏幕上的「左键」", "触控板模式"),
        ("轻点按钮本身", "直接触摸模式"),
    ],
    (7, 1): [("QQ 门户群", "从官网进入"), ("Discord", "两个平台选一个就好")],
    (7, 4): [("加入服务器", "电脑单击一次")],
    (7, 5): [("地名代表不同线路", "都进入同一个世界"), ("看延迟和信号", "先试毫秒数较低且稳定的")],
    (7, 7): [("直接连接", "要自己输入地址"), ("加入服务器", "选好预设线路，用左边这个")],
    (7, 8): [("手动输入地址", "界面改名预览"), ("取消", "返回线路列表")],
    (8, 1): [("绑定指令", "123456 只是示例")],
    (8, 2): [("复制绑定指令", "先留着游戏窗口")],
    (8, 10): [("首次注册", "只在游戏内设密")],
    (8, 12): [("已经注册", "用 /login 登录")],
    (9, 4): [("E 打开或关闭物品栏", ""), ("快捷栏", "电脑可用数字键 1 到 9")],
    (9, 6): [("点击搜索栏", "输入 hongshaoyu"), ("鼠标移到鱼图标上", ""), ("名称和所属模组", "")],
    (9, 7): [("先看完整物品名", "这里是红烧鱼盖饭"), ("再看所属模组", "Kaleidoscope Cookery")],
    (9, 8): [("看设备名称", "这里用汤锅"), ("材料和产物", "成品在箭头右边")],
    (10, 1): [("视频设置", "主菜单或 Esc → 选项")],
    (10, 2): [("渲染距离", "先用 8 区块"), ("模拟距离", "先用 6 区块")],
    (10, 3): [("Motiquies", "滚动左边的分类")],
    (10, 4): [("优化设置", ""), ("减少重复计算", "按需开启")],
    (10, 5): [
        ("机械动力放置检查缓存", "手持传动杆时可以试试"),
        ("精简方块实体变换", "工作台多时可单独试"),
        ("Apply 应用", "确认刚才的改动"),
        ("完成", "再回游戏里对比"),
    ],
    (10, 6): [("动画调度", "一次只改一项"), ("Xaero 地图", "不适合再关回去")],
    (10, 7): [("功能开关", ""), ("击杀与伤害提示", ""), ("Tab 在线名单", "")],
    (10, 9): [("DH 远景与同步", "新装默认关闭"), ("Apply 应用", "修改后重新进服")],
    (10, 12): [("画面预设", ""), ("自选优化", ""), ("主菜单快捷入口", "控制入口是否显示")],
    (10, 13): [
        ("画面选项", "前两行有六项"),
        ("远景和地图", "下排还有三项"),
        ("应用", "有改动时点这里"),
    ],
    (10, 15): [("开启附近同步", ""), ("停止同步 / 预载", "已下载的地图会保留")],
    (10, 16): [("同步半径", "0 表示当前区域"), ("预载周边", "半径 1 共九个区域")],
    (10, 17): [("等待服务器确认", "稍后再选范围"), ("刷新状态", "查看当前进度")],
    (10, 18): [("提前下载地图", "需要原绑定验证")],
    (10, 20): [("预载完成", ""), ("下次连接时同步", "按需开启")],
    (11, 8): [("手动恢复", "在官网更新器说明里"), ("旧版更新重试说明", "先备份再操作")],
    (11, 10): [
        ("先核对 3.5.0", "完全退出游戏"),
        ("备份后替换", "原 JAR 备份到 mods 外"),
        ("下载独立更新器 ZIP", "只在手动修复时使用"),
    ],
    (11, 12): [("Motiquies 数据迁移", "先关闭旧游戏")],
    (11, 13): [("粘贴旧游戏目录", "包含 options.txt 的文件夹"), ("检查", "点输入框右边的按钮")],
    (11, 14): [("填自己的目录", "这是安卓示例"), ("检查", "确认路径后再点")],
    (11, 15): [
        ("路标和 JEI", "分别打开查看"),
        ("选择要合并的来源", ""),
        ("键位与个人文件", "只选需要的内容"),
        ("预览并导入", "下一页还可核对"),
    ],
    (11, 17): [("已导入", "再核对实际游戏内容")],
    (12, 4): [("先记下具体错误", "图中是获取下载信息失败")],
    (12, 6): [
        ("全局设置", "右上角的齿轮"),
        ("启动器设置", "左侧"),
        ("资源平台下载源", "别动上面的游戏内容下载源"),
    ],
    (12, 7): [("尽量使用镜像源", "点文字左边的小圆圈")],
    (12, 13): [("实际内存分配", "这里显示 4096 MB")],
    (12, 15): [("渲染器", "核对完整名称"), ("SFPEW", "确认已禁用")],
    (12, 16): [
        ("渲染设置", "全局选项"),
        ("分辨率规则", "选择百分比"),
        ("游戏窗口分辨率", "图中 100%，可以试 60%"),
    ],
    (12, 17): [("DH 远景与同步", "先留报错，再取消勾选"), ("Apply 应用", "然后重新进服")],
    (13, 3): [("安装与下载", "按出错阶段查看"), ("反馈模板", "只填知道的项目")],
    (13, 4): [("导出错误报告", "PCL2 示例")],
    (13, 7): [("分享日志", "先留在本机检查")],
    (13, 8): [("运行日志", "图中为灰色，点不了"), ("版本文件夹", "在里面找 latest_game.log")],
    (13, 15): [("联合记录", "同时收集 CPU、GPU 和 spark 信息")],
}


def point(frame, pose, k):
    b = frame.marks[k]
    s, x, y = pose
    return x + (frame.x + b.x) * s, y + (frame.y + b.y) * s


def timing_for(frame, t, k, prior):
    first = t - frame.ticks[k]
    left = frame.ticks[k + 1] - t
    span = first + left
    # Only the initial scroll between two website sections has this long travel.
    scroll = k == 0 and frame.scroll and prior and prior.file == frame.file and frame.key != (3, 5)
    compact = span < 4.5
    lead = 1.60 if scroll else (0.19 if compact else 0.43) if not k else 0.18
    age = first - lead
    return age, left, span, lead


def visible_edge(r):
    x, y, w, h = r
    return min(x, 1920 - x - w, y, 889 - y - h)


def box_op(frame, k, r, age, left):
    op = gate(age, 0.08, 0.36) * gate(left, 0.08, 0.49) * gate(visible_edge(r), 10, 29)
    if k == 0 and frame.key in CHANGES:
        op *= gate(left, 0.43, 0.83)
    if frame.desk:
        op *= deskart.loupe_opacity(frame, r, age, left, k)
    return op


def target_label(frame, k, t, r, age, left, span, lead):
    i = frame.item
    name, qual = subcue(i, k, t, len(frame.marks))
    h = trace_hint(frame, k, t)
    limit = min(
        836,
        max(
            477,
            measure(name, 54, "Bold") + 47,
            measure(qual, 40, "Medium") + 42,
            measure(h[0], 37, "Medium") + 40 if h else 0,
        ),
    )
    # Pick the side with space at the final pose. Panning cannot flip a label to the other side.
    if frame.desk:
        x, y, w, h0 = r
        show = age + lead - (0.88 if k else 1.34)
        op = box_op(frame, k, r, age, left) * gate(show, 0, 0.32)
        return (x + w * 0.5, y + h0), deskart.CENTRE, name, qual, show, min(838, limit), op, h
    compact = span < 4.5
    start = (0.57 if compact else 0.87) if not k else 0.38
    if lead > 1:
        start = 1.64
    show = age + lead - start
    op = gate(left, 0.15, 0.48) * gate(show, 0, 0.32) * gate(visible_edge(r), 10, 28)
    if k == 0 and frame.key in CHANGES:
        op *= gate(left, 0.43, 0.83)
    return (
        pin(r, 0.5, 0),
        (960, 83),
        name,
        qual,
        show * (1.22 if compact else 1),
        min(1784, limit),
        op,
        h,
    )


# A screen keeps its own coordinate system during a pan. Reserve a strip of real paper
# above the screen before projecting it onto the final frame, also for tip and ring.
def lane(frame, r=None):
    if frame.desk:
        return (1.0, 0.0, 0.0)
    s = 740.0 / 889
    return (s, 960 * (1 - s), 144.0)


def movie_rect(frame, r):
    s, x, y = lane(frame)
    return r[0] * s + x, r[1] * s + y, r[2] * s, r[3] * s


def lesson_head(c, f, name, detail, action, age, hold, r=None, extra=None):
    if hold <= 0.001:
        return
    # Place type on clear paper. Its short underline is aligned to the column being indicated.
    qual = detail
    op = hold
    d = 0 if not extra else gate(extra[1], -0.11, 0.32)
    if extra and d >= 0.5:
        qual = extra[0]
    dd = 1 - 2 * min(d, 1 - d)
    active = action or ""
    sw = min(235, measure(active, 37, "Medium")) if active else 0
    nw = min(756, measure(name, 56, "Bold"))
    ow = min(
        763, max(measure(detail, 41, "Medium"), 0 if not extra else measure(extra[0], 41, "Medium"))
    )
    p = (1920 - nw - (sw + 60 if active else 0) - (ow + 72 if ow > 0 else 0)) * 0.5
    if active:
        hand(c, active, p, 86, 37, (age + 0.07) / 0.48, 236, teal, "l", op)
        line(c, (p + sw + 28, 46), (p + sw + 28, 93), alpha(mid, op), 3.6, out(age / 0.44))
        p += sw + 60
    hand(c, name, p, 89, 56, age / 0.57, 760, ink, "l", op, "Bold")
    if ow > 0:
        x0 = p + nw + 36
        dot(c, x0, 69, 5.8, alpha(teal, op))
        hand(c, qual, x0 + 36, 85, 41, (age - 0.09) / 0.58, 764, teal, "l", op * dd)
    if r:
        midx = max(172, min(1748, r[0] + 0.5 * r[2]))
        k = gate(age, -0.02, 0.32)
        legx = mix(960, midx, k)
        curve(
            c,
            [
                (legx - 130, 119),
                (legx - 71, 119, legx - 43, 125, legx, 125),
                (legx + 43, 125, legx + 71, 119, legx + 130, 119),
            ],
            alpha(teal, op * 0.82),
            4.2,
            out(age / 0.64),
        )


def indicator(frame, k, p, r, age, left, span, lead, op):
    b = frame.marks[k]
    if b.action == "read" or op <= 0.001:
        return None
    tx, ty = point(frame, p, k)
    tap = frame.phone or frame.key == (6, 1)
    show = gate(age, 0.33, 0.86) * gate(left, 0.08, 0.45) * gate(visible_edge(r), 9, 29)
    # The short approach is in screen space. The final contact is in the capture's space.
    manual = b.action in ("drag", "up")
    if manual:
        q = gate(age, 1.15, min(3.37, span - 1))
        w, h = r[2:]
        if b.action == "drag":
            tx += w * 0.69 * (q - 0.5)
        else:
            ty -= h * 0.35 * q
        return (tx, ty, 0, True, 1.13, show * (1 - gate(age, 3.83, 4.37)))
    hit = b.action in ("click", "right", "double")
    when = 0.83 if b.action != "double" else 1.08
    ring = (when - left) / (0.72 if b.action != "double" else 0.41) if hit else 0
    if b.action == "double" and 0 < ring < 2:
        ring %= 1
    if b.action == "double" and ring >= 2:
        ring = 0
    # Move in near the action. Long reads should never have a pointer over the word.
    timeleft = left - (when if hit else 0.86)
    intro = min(1.42, max(0.48, span - lead - 1.32))
    if tap:
        show *= gate(intro - timeleft, 0.08, 0.46)
        if b.action == "point":
            show *= 0.76
        # A small touch dot is placed on the centre of the real radio button.
        scale = min(1.04, max(0.51, min(r[2:]) / 78))
        if frame.key in ((6, 17), (6, 20), (12, 7)):
            scale = 0.59
        if b.action == "point":
            ring = 0
        return tx, ty, ring, True, scale, show
    approach = 1 - gate(timeleft, 0, intro)
    sign = 1 if tx < 1630 else -1
    x, y = pointer_move((tx + 95 * sign, ty + (66 if ty < 714 else -64)), (tx, ty), approach)
    show *= gate(approach, 0.015, 0.60)
    if k == 0 and frame.key in CHANGES:
        show *= gate(left, 0.38, 0.59)
    return x, y, ring, False, 0.87, show


# indicator end


def footage(c, frame, fr, prior=None, nextframe=None):
    i = frame.item
    t, total, u, L = elapsed(i, fr)
    p, k = frame.lens(t, prior)
    if frame.desk:
        return deskart.present(c, frame, p, t, k, prior)
    # Never draw guide text on a button, another UI label or a taskbar.
    background(c)

    def open_view():
        scale, dx, dy = lane(frame)
        c.save()
        c.clipRect(R(0, 142, W, 748))
        c.translate(dx, dy)
        c.scale(scale, scale)
        screen(c, frame, p, t)

    if not frame.focus:
        open_view()
        c.restore()
        q = gate(t, 0.1, 0.66) * (1 - gate(t, L - 0.73, L - 0.09))
        a, b = i.keys[0], i.keys[1] if len(i.keys) > 1 else ""
        fade = gate(t, L * 0.47, L * 0.47 + 0.52) if b else 0
        for m, word in enumerate((a, b)):
            if not word:
                continue
            op = q * (fade if m else 1 - fade)
            hand(c, word, 960, 91, 54, (t - (0.47 * L if m else 0.18)) / 0.53, 1400, ink, "c", op)
            if i.ch in (4, 5, 6):
                spin(c, 960 - min(1400, measure(word, 54, "Medium")) / 2 - 52, 70, 20, t, op, teal)
        return
    age, left, span, lead = timing_for(frame, t, k, prior)
    r = place(p, frame.focus[k])
    opacity = box_op(frame, k, r, age, left)
    open_view()
    if opacity > 0.001:
        col = 0xFFFFC45A if frame.dark else 0xFF007984
        if frame.key in GUIDE_INSETS:
            spotlight(c, r, opacity)
        atom(c, *r, age - 0.11, opacity, col)
        tip = indicator(frame, k, p, r, age, left, span, lead, opacity)
        if tip:
            guide_cursor(c, *tip)
    c.restore()
    if age > 0.09:
        loc, where, name, qual, show, mw, aa, h = target_label(
            frame, k, t, r, age, left, span, lead
        )
        if aa > 0.001:
            ac = frame.marks[k].action
            touch = frame.phone or frame.key == (6, 1)
            how = {
                "read": "找这里",
                "point": "看这里",
                "up": "向上滑",
                "drag": "拖动",
                "right": "右击",
                "click": "轻点" if touch else "单击",
                "double": "双击",
            }[ac]
            if frame.key == (13, 4):
                how = "报错窗口局部"
            if frame.key == (6, 1):
                how = "安卓教程页"
            if frame.key in [(8, 10), (8, 12)]:
                how = "聊天栏局部"
            if frame.site and ac != "click":
                how = "下载页"
            lesson_head(c, frame, name, qual, how, show, aa, movie_rect(frame, r), h)


# cue end
# LOCAL DETAIL
def room_action(c, f, p, t):
    key = f.key
    s, l, top = p
    if key in CLOSED:
        # Use an unoccluded original image before the action, then reveal the menu.
        elapsed = t - f.ticks[1]
        # Menu state changes on a click. Dissolving would show two sets
        # of labels at the same time. The lens and focus ring still ease.
        q = float(elapsed >= -0.30)
        if not q:
            pic(c, CLOSED[key], l, top, s * f.width, s * f.height)
        if key == (3, 8) and q > 0:
            # The native unchecked graphic is the neighbouring box in this same ribbon.
            op = 1 - gate(t, f.length - 0.71, f.length - 0.55)
            if op:
                pic(c, f.file, l + 657 * s, top + 84 * s, 17 * s, 17 * s, op * q, (657, 59, 17, 17))
    if key in AFTER:
        if t - f.ticks[1] >= -0.30:
            pic(c, AFTER[key], l, top, s * f.width, s * f.height)
    if key in ((2, 3), (2, 4)):
        # Demonstration VM product and machine identifiers are irrelevant to memory and architecture.
        box(c, l + 473 * s, top + 344 * s, 372 * s, 45 * s, 1, white)
        for j in range(2):
            box(
                c,
                l + 479 * s,
                top + (349 + 24 * j) * s,
                (233 - 40 * j) * s,
                10 * s,
                3 * s,
                0xFFDCE6EE,
            )
    if key == (3, 16):
        pt = int(gate(t, 0.6, min(f.length * 0.58, 6)) * 44)
        x = l + (151 + pt * 8) * s
        box(c, x, top + 97 * s, 619 * s, 34 * s, 0, 0xFF012456)
        box(c, x, top + 118 * s, 8 * s, 1.7 * s, 0, alpha(white, 0.59 + 0.4 * cos(6 * t)))
    if key == (3, 18):
        q = gate(t, 0.47, 0.66)
        if q < 1:
            box(c, l + 501 * s, top + 98 * s, 552 * s, 31 * s, 0, alpha(0xFF012456, 1 - q))
    if key == (4, 3) and t > f.ticks[1]:
        # Move the selection cue only when the user actually chooses the second entry.
        if t - f.ticks[1] > 0.64:
            q = gate(t - f.ticks[1], 0.64, 1.11)
            box(
                c,
                l + (f.x + 64) * s,
                top + (f.y + 77) * s,
                600 * s,
                19 * s,
                0,
                alpha(0xFF50BDF3, q * 0.26),
                alpha(sky, q),
                1,
            )


# SCENE
