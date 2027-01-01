"""White wake. The 16:9 closing refrain uses the desk, filmed water and the original vector signature.
Lookups remain on their baseline through the wipe. No external UI simulation."""

from pen import *
from lesson_ids import tag
from shore import native, Rush
import folio as mat
from caption import hand
import choreography as _motion
import cv2

DARK = 0xFF262A41
PAPER = 0xFFF7F5FC
LENGTH = 606
MILESTONES = [
    (
        "从这里出发",
        "先挑一集，跟着自己的设备操作",
        [(1, "第一次用电脑"), (6, "用安卓手机"), (10, "玩过旧版本")],
    ),
    (
        "准备好出发了",
        "记下内存和可用空间，再开始安装",
        [(2, "第一次安装"), (14, "电脑总弹窗"), (15, "保留 360 安装")],
    ),
    ("从主菜单出发", "下次从解压后的文件夹启动", [(7, "已经看到主菜单"), (11, "遇到安全提示")]),
    (
        "选好你的入口",
        "原来的标准 ZIP 可以留着继续用",
        [(7, "已经装好游戏"), (4, "PCL2 提示无法下载")],
    ),
    ("装好再启程", "记住这次选择的游戏实例", [(7, "已经看到主菜单"), (12, "依赖下载失败")]),
    ("带上新实例", "下次在 Prism 中双击新建的实例", [(7, "已经看到主菜单"), (12, "安装没有完成")]),
    (
        "下一站，海滨",
        "下次打开 Zalith，选今天装好的实例",
        [(7, "已经看到主菜单"), (13, "手机启动后闪退")],
    ),
    ("在海滨见", "下次用同一个玩家名和账号进入", [(8, "第一次进入世界"), (12, "连接没有成功")]),
    ("去看看这个世界", "不知道配方时，在物品上按 R", [(9, "调整流畅度和地图"), (13, "记录卡顿")]),
    ("找到舒服的节奏", "一次只改一项，去同一个地点试试", [(13, "还是不流畅"), (8, "回到游戏里")]),
    (
        "接着上次的旅程",
        "核对新游戏里的资料，保留可用的备份",
        [(7, "准备重新进服"), (12, "更新后无法启动")],
    ),
    (
        "看清提示再继续",
        "先核对来源和文件，有威胁提示就停下",
        [(2, "回到电脑安装"), (13, "带着截图求助")],
    ),
    ("留下最后一条线索", "记下出错时间和最后成功的一步", [(13, "还没有解决"), (7, "重新尝试进服")]),
    (
        "下次上线见",
        "原始日志自己留好，只分享检查过的副本",
        [(0, "重新选择路线"), (9, "回看性能设置")],
    ),
    (
        "让电脑回到日常",
        "重启后复查网页、压缩包和实时保护",
        [(2, "正常安装"), (15, "保留 360 安装")],
    ),
    (
        "按提示继续",
        "来源不明的拦截先核查，再决定下一步",
        [(7, "已看到主菜单"), (14, "整理电脑"), (11, "核对文件")],
    ),
]
COLS = [0xFF9FD9E6, 0xFFA6C2EF, 0xFFE8C1F0, 0xFFF0A7A2, 0xFFF5BD88, 0xFFFDD67D, 0xFFB6CA96]


@lru_cache(2)
def bits(seed):
    r = random.Random(seed * 31 + 8934)
    out = []
    for j in range(31):
        x = r.uniform(-27, 1924)
        if 241 < x < 1670 and j % 2:
            x = r.choice([r.uniform(29, 211), r.uniform(1702, 1870)])
        out.append(
            (
                x,
                r.uniform(845, 1677),
                r.uniform(-138, 138),
                r.uniform(7, 16),
                r.uniform(1.88, 3.67),
                r.uniform(-0.04, 0.26),
                COLS[j % 7],
            )
        )
    return out


def motes(c, seed, t, paper):
    if t < 0 or t > 1.73:
        return
    for j, (x, dist, d, l, k, delay, col) in enumerate(bits(seed)):
        s = (t - delay) / 1.45
        if not 0 < s < 1:
            continue
        p = (1 - math.exp(-k * s)) / (1 - math.exp(-k))
        y = 1120 - dist * p
        if y < 0 or y > 1090:
            continue
        x += d * p + 35 * sin(j + 6 * s) * s
        if 212 < x < 1700 and 111 < y < 924:
            continue
        c.save()
        c.translate(x, y)
        c.rotate(j * 35 + 266 * p)
        box(
            c,
            -l * 0.45,
            -l * 0.62,
            l * 0.9,
            l * 1.24,
            1.76,
            alpha(col, (0.66 if paper else 0.89) * (1 - gate(s, 0.51, 0.97))),
        )
        c.restore()


def arch(u):
    # Adapt the chord of the vertical original to a 16:9 arc with the same sag-to-height ratio.
    u = sat(u)
    y = 1136 - 1354 * (0.78 * herm(u) + 0.22 * gate(u, 0.035, 0.87))
    p = sk.Path()
    p.moveTo(-10, y + 169)
    p.cubicTo(635, y - 56, 1285, y - 56, 1930, y + 169)
    p.lineTo(1930, 1101)
    p.lineTo(-10, 1101)
    p.close()
    return p


def glass(img, phase):
    # Blur luminance at 1/12 size, keep the movement of the original real seafront take.
    pix = img.toarray(colorType=sk.ColorType.kBGRA_8888_ColorType)
    l = cv2.resize(pix, (160, 90), interpolation=cv2.INTER_AREA)
    l = cv2.cvtColor(l, cv2.COLOR_BGRA2GRAY)
    l = cv2.GaussianBlur(l, (0, 0), 2.21 + phase * 1.25)
    l = l.astype(np.float32)
    x = (l - (0.91 * l.mean() + 11)) * 0.205
    return x


def pigment(c, light, mode):
    if mode == 0:
        rgb = (137, 103, 79)
        scale = 0.86
    elif mode == 1:
        rgb = (63, 42, 38)
        scale = 0.82
    else:
        rgb = (252, 247, 247)
        scale = 0.54
    a = np.empty((90, 160, 4), np.uint8)
    for ch, n in enumerate(rgb):
        a[:, :, ch] = (n + scale * light).clip(0, 255).astype(np.uint8)
    a[:, :, 3] = 255
    pic(c, native(a), 0, 0, W, H)


def steer(c, filmno, t, paper):
    from routes import T

    flows = MILESTONES[filmno][2]
    checks = ('核对全名','读清选项','复查结果') if MILESTONES[filmno][0]=='动手前，再想一遍' else ()
    n = len(flows)
    w = 683 if n == 2 else 490
    dx = w + 30
    x0 = 960 - ((n - 1) * dx + w) * 0.5
    for j, (id, label) in enumerate(flows):
        age = t - 1.41 - 0.125 * j
        p = _motion.arrive(age, 0, 0.57)
        if p < 0.003:
            continue
        x = x0 + j * dx
        y = 720 + 42 * (1 - p)
        a = mat.accents[T[id].color]
        fill = white
        mat.card(c, x, y, w, 198, 30, fill, p, 1.27 if paper else 0.92)
        num = _motion.arrive(age, 0.055, 0.42)
        top = y + 37 + 11 * (1 - num)
        box(c, x + 34, top, 112, 123, 23, alpha(mat.pair(a, white, 0.905), p * num))
        centered(c, ('一','二','三')[j] if checks else tag(id), x + 90, top + 61, 59, a, "Bold", 100, p * num)
        _motion.words(
            c,
            tx,
            age,
            label,
            x + 175,
            y + 75,
            33,
            mat.slate,
            "Medium",
            "l",
            w - 195,
            op=p,
            wait=0.09,
            lift=8,
        )
        _motion.words(
            c,
            tx,
            age,
            checks[j] if checks else T[id].title,
            x + 175,
            y + 145,
            48,
            mat.deep,
            "Bold",
            "l",
            w - 205,
            op=p,
            wait=0.15,
            lift=10,
        )


def dark(c, filmno, t, lum):
    pigment(c, lum, 1)
    a = _motion.action(t, 1.13, 1.61)
    text, detail, _ = MILESTONES[filmno]
    s = "第 " + tag(filmno) + " 集" if filmno else "入门指南"
    tx(c, "Motiquies    /    " + s, 960, 196, 36, 0xFFA6E9E5, "Medium", "c", 984, a)
    centered(c, text, 960, 385, 146, PAPER, "Bold", 1630, a)
    tx(c, detail, 960, 569, 49, PAPER, "Medium", "c", 1510, _motion.action(t, 1.40, 1.93))
    steer(c, filmno, t, False)


def paper_end(c, no, t, lum):
    pigment(c, lum, 2)
    mark(c, 474, 200, 972, t - 4.92, 1, 1.53)
    op = _motion.action(t, 5.67, 6.32)
    tx(c, "motiquies.yuchan.moe", 960, 557 + 12 * (1 - op), 58, 0xFF1B2942, "Bold", "c", 1186, op)
    steer(c, no, t, True)


def front(c, layer, q):
    if q <= 0:
        return
    if q >= 1:
        return layer()
    c.save()
    c.clipPath(arch(q), True)
    layer()
    c.restore()


def tail(c, no, t, img):
    # Draw each page underneath one rising, curved reveal; typography itself stays still.
    if t < 0.85:
        return
    lum = glass(img, gate(t, 1.12, 1.58) * (1 - gate(t, 4.46, 5.03)))
    if t < 1.6:
        front(c, lambda: pigment(c, lum, 0), (t - 0.85) / 0.56)
    if t < 5.26:
        front(c, lambda: dark(c, no, t, lum), (t - 1.04) / 0.53)
        motes(c, no, t - 1.01, False)
    if t >= 4.613:
        front(c, lambda: paper_end(c, no, t, lum), (t - 4.613) / 0.617)
        motes(c, no + 23, t - 4.65, True)


def close_lesson(c, film, fr, movie):
    from episodes import look

    t = fr / 60
    L = film.ends / 60
    if t <= 1.61:
        look(c, film, movie, t, L, True)
    if t >= 0.85:
        img = movie((movie.n - 2) * (0.45 + 0.55 * t / L))
        tail(c, film.no, t, img)


def feedback(n):
    if MILESTONES[n][0]=='动手前，再想一遍':return '核对全名　读清选项　复查结果'
    return "　".join(f"第 {tag(i)} 集 · {text}" for i, text in MILESTONES[n][2])


def captions(n):
    return [(88, 273, MILESTONES[n][1]), (307, 596, feedback(n))]
