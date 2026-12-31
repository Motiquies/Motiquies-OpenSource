"""A continuous walk from the bay to a workstation and back. Each prop takes the place of
the previous prop in the air. Captured UIs use a separate, anchor-based camera."""

from studiofilm import *
from focus_map import anchored, menu_rect, hmcl_settings
from second_look import action as second_action


def timing(g):
    return {k: "%02d:%02d" % (v[0].start // 3600, v[0].start // 60 % 60) for k, v in g.items()}


def bridge(c, t, marks):
    study(c, t, 1)
    # Old version? The timeline splits in place instead of hiding the jump times in a footer.
    u = gate(t, 0.8, 3.13)
    x = 737 - 289 * u
    prop(c, folder, x, 491, 1.43, t, out(t / 1.04), "旧客户端", "", False, angle=-2.7 + 1.8 * u)
    for k, n in enumerate(["设置", "地图", "存档"]):
        prop(
            c,
            page,
            x - 100 + k * 109,
            281 - (k % 2) * 22,
            0.60,
            t,
            out((t - 0.57 - 0.19 * k) / 0.95),
            n,
            False,
            angle=k * 6 - 5,
        )
    for j in range(2):
        tap = 1.34 + 2.6 * j
        y = 292 + 331 * j
        col = blue if not j else teal
        pts = [(x + 267, 473), (923, 472, 920, y, 1099, y), (1302, y)]
        curve(c, pts, col, 4, out((t - tap) / 1.35))
        on = out((t - tap - 1.1) / 0.62)
        dot(c, 1302, y, 11, white, col, 4, on)
        hand(
            c, ["更新与迁移", "遇到问题"][j], 1358, y - 24, 62, t - tap - 1, 466, ink, weight="Bold"
        )
        hand(c, marks[11 + j], 1358, y + 57, 63, t - tap - 1.25, 410, col)
    v = gate(t, 3.86, 6.77)
    if v:
        small_word(c, "旧资料先备份", 435, 808, t - 4.4, 675, 1, 0, teal, 51)


def unpack(c, t, L):
    study(c, t, 2)
    a = gate(t, 1.1, 3.63)
    x = 744 - 297 * a
    prop(c, page, x, 436, 1.73 - a * 0.43, t, out(t / 0.84), "ZIP", True, angle=-5 + 0.3 * t)
    small_word(c, "PCL2 便携版", x, 775, t - 0.5, 632, 1, 0, navy, 53)
    # After unpacking the outer file remains intact.
    prop(c, folder, 1380, 491, 1.47, t, out((t - 1.44) / 1.48), "新文件夹", "", False, angle=2)
    for n, cap in enumerate(("PCL", "ZIP", "CMD")):
        s = gate(t, 1.48 + n * 0.27, 3.86 + n * 0.33)
        if 0 < s:
            prop(
                c,
                page,
                mix(x, 1245 + 135 * n, s),
                mix(433, 290 + (n % 2) * -28, s) - 175 * sin(pi * s),
                0.63,
                t,
                out(s * 4),
                cap,
                n == 1,
                angle=9 * (-1 + n) + 8 * sin(s * pi),
            )
    leg(c, [(698, 388), (821, 216, 1061, 213, 1242, 364)], t, 1.46, teal, 5, 1.3, 1.46)
    small_word(c, "全部解压", 1380, 784, t - 2.37, 554, 1, 0, teal, 51)


def recovery(c, i, t):
    study(c, t, 2)
    s = t - i.local[1] / 60
    v = gate(s, -1, 1)
    last = t - i.local[2] / 60
    prop(
        c,
        folder,
        838 - 316 * v,
        440,
        1.56,
        t,
        out(t / 0.89),
        "未完成的安装",
        "",
        False,
        angle=-2.1 + 1.5 * v,
    )
    if t > 1.04:
        x = 948 - 350 * v
        prop(c, page, x, 256, 0.81, t, out((t - 1) / 0.82), "ZIP", True, angle=4)
        small_word(c, "取消重复起名", 838 - 316 * v, 771, t - 1.46, 641, 1 - v, 0, navy, 55)
    if s >= -1.37:
        prop(
            c,
            folder,
            1400,
            446,
            1.4,
            t,
            out((s + 1.31) / 1.47),
            "patch/recovery",
            "",
            False,
            angle=2,
        )
        q = gate(s, 0.36, 3.85)
        if q > 0:
            prop(
                c,
                page,
                mix(564, 1397, q),
                mix(325, 247, q) - 149 * sin(q * pi),
                0.66,
                t,
                out(q * 6),
                "旧文件",
                False,
                angle=3,
            )
            leg(
                c,
                [(658, 333), (787, 192, 1188, 98, 1358, 293)],
                t,
                1.88,
                teal,
                5,
                i.local[1] / 60 + 0.51,
                1,
            )
        small_word(c, "新版脚本", 509, 755, s + 0.24, 597, 1, 0, navy, 58)
        small_word(
            c, "可能移入恢复目录", 1391, 755, s + 1, 700, 1 - gate(last, -0.23, 0.12), 0, teal, 51
        )
        small_word(c, "先备份存档", 1391, 755, last + 0.13, 720, 1, 0, warm, 54)


def triple_choice(c, t, items, labels):
    study(c, t, 0)
    a = gate(t, 0.39, 2.8)
    prop(c, page, 936 - 481 * a, 429, 1.72 - 0.43 * a, t, out(t / 0.85), "ZIP", True, angle=-4)
    small_word(c, "标准整合包", 936 - 481 * a, 753, t - 0.67, 610, 1, 0, navy, 50)
    for j, nm in enumerate(items):
        v = t - j * 0.81 - 0.85
        y = 254 + j * 217
        curve(c, [(644, 441), (864, 455, 888, y, 1116, y)], navy, 3.8, out(v / 1.46))
        dot(c, 1116, y, 12, white, teal, 4, out((v - 0.86) / 0.44))
        hand(c, nm, 1184, y + 15, 65, v - 1, 461, ink, weight="Bold")
        hand(c, labels[j], 1536, y + 15, 50, v - 1.26, 293, teal)


# OPENING ROUTES
class Play:
    def __init__(self, it, items, g):
        self.i = it
        self.items = items
        self.groups = g
        self.marks = timing(g)
        self.k = (it.ch, it.index)
        self.prev = items[it.globalidx - 1]
        self.nxt = items[it.globalidx + 1] if it.globalidx + 1 < len(items) else None
        self.cap = None
        self.rushes = {}
        if it.file:
            self.f = Frame(it)
            self.bp = Frame(self.prev) if self.prev.file else None
            self.af = Frame(self.nxt) if self.nxt is not None and self.nxt.file else None

    def vid(self, path):
        if path not in self.rushes:
            self.rushes[path] = Rush(path)
        return self.rushes[path]

    def when(self, n):
        i = self.groups[self.i.ch][n]
        return "%02d:%02d" % (i.start // 3600, i.start // 60 % 60)

    def close(self):
        for v in self.rushes.values():
            v.close()
        self.rushes.clear()

    def draw(self, b, c, fr):
        from cinema import route

        c.clear(white)
        c.save()
        try:
            dark = route(self, c, fr)
        finally:
            c.restore()
        subtitle(c, self.i, fr, dark)


# PLAY ROUTER
def module(c, t, x, y, w, h, count, got, q=1, danger=False):
    # Memory is deliberately shown as a share of a fixed-size stick, no invented measurement.
    c.save()
    c.translate(x, y)
    form(
        c,
        [
            (0, 0),
            (w, 0),
            (w, h * 0.43),
            (w - 12, h * 0.44),
            (w - 12, h * 0.55),
            (w, h * 0.56),
            (w, h),
            (w * 0.59, h),
            (w * 0.59, h - 13),
            (w * 0.575, h - 13),
            (w * 0.575, h),
            (0, h),
            (0, h * 0.56),
            (13, h * 0.55),
            (13, h * 0.44),
            (0, h * 0.43),
        ],
        0xFFF4F9FF,
        blue,
        4.2,
        q,
    )
    size = (w - 99) / count
    v = out((q - 0.11) / 0.89)
    for j in range(count):
        x0 = 51 + j * size
        level = sat(got - j)
        box(c, x0, 28, size - 15, h - 87, 7, 0xFFDEEBFA, navy, 2.6, out((q - 0.045 * j) / 0.6))
        if level > 0:
            box(
                c,
                x0 + 2,
                30,
                (size - 19) * level,
                h - 91,
                5,
                0xFFF6BE75 if danger else 0xFF43BEB7,
                None,
                0,
                v,
            )
        for b in range(4):
            line(
                c,
                (x0 + 20 + round(size * 0.145) * b, h - 51),
                (x0 + 20 + round(size * 0.145) * b, h - 37),
                mid,
                2,
                v,
            )
    for i in range(58):
        a = 32 + (w - 64) * i / 58
        if abs(a - w * 0.58) < 30:
            continue
        box(c, a, h - 21, (w - 64) / 58 - 6, 17, 1, 0xFFD6AD58, None, 0, v)
    dot(c, 26, 21, 6, white, mid, 2, v)
    dot(c, w - 26, 21, 6, white, mid, 2, v)
    c.restore()


def mem_scene(c, i, t, cut, L):
    study(c, t, 3)
    k = i.ch, i.index
    phone = k == (2, 10)
    warn = k == (12, 14)
    a, b, x, y, amount, note = i.params
    nextinf = gate(t, cut - 0.52, cut + 0.93)
    count = 8
    lim = float(amount)
    dz = gate(t, 1.08, 4.67) if k != (2, 7) else gate(t, 0.6, 4.42)
    if k == (2, 7):
        dz = 0.5 + dz * (lim - 0.5)
    else:
        dz = lim * dz
    off = 128 * gate(t, cut - 1, cut + 1.52) if phone else 0
    # Match positions across the two examples so that the allocation really changes.
    slide = 0 if k == (2, 7) else (1 - gate(t, 0.03, 1.19)) * 52
    top = 327 + slide
    xpos = 299 - off
    v = 1 if k == (2, 7) else out(t / 0.98)
    w = 1322
    module(c, t, xpos, top, w, 215, count, count * dz, v, warn)
    pe = gate(t, 1.14, 2.54)
    curve(
        c,
        [(xpos, top - 25), (xpos, top - 62), (xpos + w, top - 62), (xpos + w, top - 25)],
        navy,
        3.8,
        out((t - 0.2) / 1.45),
    )
    hand(c, a + "    " + b, xpos + w * 0.5, 211, 77, (t - 0.29) / 0.98, 982, navy, "c", 1, "Bold")
    ix = xpos + 48 + dz * 1216
    q = gate(t, 2.4, 3.59)
    if warn:
        name = "低内存兼容判断线"
        detail = y
        curve(c, [(ix - 5, top - 27), (ix - 5, top + 240), (ix - 141, top + 287)], warm, 4, q)
        hand(c, name + "   " + detail, ix - 153, top + 320, 55, (t - 3.01) / 0.84, 1004, warm, "r")
    else:
        left = xpos + 59
        right = ix - 13
        if right - left > 8:
            curve(
                c,
                [(left, top + 15 + 204), (left, top + 253), (right, top + 253), (right, top + 217)],
                teal,
                4,
                q,
            )
            hand(
                c,
                x + "   " + y,
                (left + right) * 0.5,
                top + 331,
                54,
                (t - 2.73) / 0.92,
                max(510, right - left + 61),
                teal,
                "c",
                1,
                "Bold",
            )
            if not phone:
                hand(
                    c,
                    "留给系统和其他程序",
                    xpos + 1019,
                    top + 320,
                    43,
                    (t - 3.87) / 0.96,
                    520,
                    navy,
                    "c",
                )
                line(
                    c,
                    (xpos + 1019, top + 278),
                    (xpos + 1019, top + 222),
                    navy,
                    2.75,
                    out((t - 3.39) / 0.7),
                )
    if phone:
        prop(c, mobile, 1714, 445, 1.24, t, nextinf, "存储", 0)
        small_word(c, "10 GB", 1714, 530, t - cut - 0.64, 169, 1, 0, teal, 39)
    note0 = "独显电脑低画质试跑    720p    视距 6 区块" if k == (2, 6) else note
    note1 = "集成显卡与系统共用内存    建议整机至少 12 GB" if k == (2, 6) else note0
    if k == (2, 6):
        small_word(c, note0, 960, 816, t - 1.21, 1562, 1 - nextinf, 0, ink, 46)
        small_word(c, note1, 960, 816, t - cut - 0.2, 1544, 1, 0, ink, 46)
    else:
        small_word(c, note0, 960, 816, t - 1.53, 1544, 1, 0, ink, 46)


def insides(c, i, t, cut, L):
    k = i.ch, i.index
    study(c, t, 3)
    if k == (2, 0):
        # Motherboard traces unfold toward a single memory slot.
        c.save()
        c.translate(425 - 51 * gate(t, 1, 6), 376)
        c.rotate(-4.9 + 3.5 * gate(t, 0.81, L - 0.38))
        form(
            c,
            [
                (-251, -250),
                (791, -250),
                (812, -226),
                (812, 331),
                (778, 375),
                (-218, 375),
                (-251, 339),
            ],
            white,
            cobalt,
            4,
            out(t / 0.97),
        )
        for j in range(11):
            cx = -149 + 30 * j
            curve(
                c,
                [
                    (cx, -93),
                    (cx, -174),
                    (cx + 46, -207),
                    (307 + j * 7, -207),
                    (350 + 7 * j, -125),
                    (434, -125 + j * 13),
                ],
                mid,
                2.5,
                out((t - 0.27 - j * 0.037) / 1.18),
            )
            curve(
                c,
                [
                    (cx, 24),
                    (cx, 79),
                    (cx + 30, 123),
                    (527 - j * 14, 127),
                    (591 - j * 15, 59),
                    (713, 62),
                ],
                teal,
                2,
                out((t - 1.38 - j * 0.03) / 1.57),
            )
        prop(c, processor, 32, -25, 1, t, out((t - 0.21) / 1.06), "CPU")
        for j in range(2):
            box(c, 414, -166 + 76 * j, 325, 60, 8, ice, navy, 2.8, out((t - 0.94 - j * 0.1) / 0.81))
            for z in range(7):
                box(
                    c,
                    437 + 40 * z,
                    -155 + 76 * j,
                    28,
                    35,
                    3,
                    0xFF83C9D4,
                    None,
                    1,
                    out((t - 1.2 - z * 0.087) / 0.48),
                )
        box(c, -146, 164, 826, 154, 9, ice, navy, 3, out((t - 1.8) / 0.88))
        for z in range(3):
            u = out((t - 2 - z * 0.16) / 0.91)
            cx = 25 + 228 * z
            dot(c, cx, 241, 66, white, navy, 2.6, u)
            for j in range(7):
                h = 2 * pi * j / 7 + min(max(t - 2.38, 0), 5) * 1.24
                curve(
                    c,
                    [
                        (cx, 241),
                        (
                            cx + 46 * sin(h + 0.8),
                            241 + 45 * cos(h + 0.8),
                            cx + 56 * sin(h),
                            241 + 56 * cos(h),
                        ),
                    ],
                    blue,
                    4,
                    u,
                )
            dot(c, cx, 241, 14, blue, None, 0, u)
        c.restore()
        for j, (a, b, z, sy) in enumerate(
            [
                ((511, 329), "处理器", "CPU", 155),
                ((1090, 280), "运行内存", "RAM", 388),
                ((1049, 604), "显卡", "GPU", 677),
            ]
        ):
            label(c, a, (1548, sy), b, z, t - 0.69 - j * 0.98, 491, 61, 0, False, 1, None, False)
        small_word(
            c, "内存  ·  可用磁盘空间  ·  系统类型", 920, 855, t - 3.63, 1240, 1, 0, teal, 48
        )
    elif k == (2, 11):
        prop(c, mobile, 505, 463, 1.86, t, out(t / 0.86), "", 0, angle=-4 + 2.15 * gate(t, 0.76, L))
        prop(c, processor, 502, 417, 0.71, t, out((t - 0.36) / 1.09), "ARM64", angle=-3)
        small_word(c, "arm64-v8a", 500, 628, t - 0.97, 275, 1, -3, navy, 44)
        for j, (y, n, v) in enumerate(zip([233, 458, 710], i.params[:3], i.params[3:])):
            label(
                c,
                (656, 412 + j * 49),
                (1263, y),
                n,
                v,
                t - 0.91 - 2.16 * j,
                701,
                72,
                0,
                False,
                1,
                None,
                False,
            )
    else:
        for j, x in enumerate((396, 943, 1511)):
            tm = t - 1.42 * j
            v = out(tm / 1.36)
            if j:
                leg(c, [(x - 370, 406), (x - 182, 408)], tm + 0.8, 1, teal, 4, 0, 0.9)
            prop(
                c, processor, x, 403 + (1 - v) * 86, 1.17, tm, v, i.params[j], angle=-3.2 + 2.3 * j
            )
            small_word(c, i.params[j + 3], x, 733, tm - 0.75, 477, 1, 0, navy, 56)
        crossnotes(c, i, t, cut)


def crossnotes(c, i, t, cut, y=139):
    d = gate(t, cut - 0.47, cut + 0.13)
    small_word(c, i.keys[0], 957, y, t - 0.71, 1594, 1 - d, 0, teal, 50)
    if len(i.keys) > 1:
        small_word(c, i.keys[-1], 957, y, t - cut + 0.25, 1557, 1, 0, teal, 51)


# HARDWARE SEQUENCE
def browser(c, x, y, w, h, t, q=1, content=""):
    a = gate(q, 0.13, 0.84)
    b = out((q - 0.47) / 0.48)
    box(c, x, y, w, h, 24, white, navy, 3.4, q)
    line(c, (x, y + 125), (x + w, y + 125), mid, 2.8, a)
    for j, col in enumerate((teal, blue, mid)):
        dot(c, x + 41 + 37 * j, y + 62, 9, col, None, 0, b)
    box(c, x + 149, y + 20, w - 215, 84, 26, pale, teal, 2.4, a)
    if content:
        tx(c, content, x + 190, y + 83, 57, ink, "Medium", "l", w - 268, b)


def homepage(c, i, t, L):
    study(c, t, 2)
    if i.index == 0:
        st = out(t / 1.34)
        dx = gate(t, 2.05, 4.27)
        x = 204 + 333 * (1 - dx)
        y = 475
        prop(c, shield, x + 300, y, 1.47, t, st, "check", angle=-3.8 + 6.8 * dx)
        for j, n in enumerate(("从官网进入", "核对文件名", "看清安全提示")):
            tick = t - 2.72 - 0.48 * j
            if tick <= 0:
                continue
            leg(
                c,
                [(x + 539, 449), (948, 468, 897, 240 + 206 * j, 1015, 240 + 206 * j)],
                t,
                1,
                teal,
                3,
                2.31 + j * 0.59,
                0.62,
            )
            checkmark(c, 1071, 239 + 206 * j, 25, out(tick / 0.73), teal, 6)
            hand(c, n, 1156, 263 + 206 * j, 62, (tick - 0.26) / 1, 710, navy)
        return
    # The small screen and the enlargement replay exactly one browser. Its outline
    # is an illustration, but the taskbar and navigation come from the verified captures.
    reached = gate(t, 5.2, 6.42)
    d = gate(t, 5.96, 7.49)
    finish = gate(t, L - 1.37, L - 0.35)
    domain = "motiquies.yuchan.moe"
    count = round(len(domain) * herm((t - 1.52) / 2.83))
    x0 = 151
    y0 = 48
    w0 = 1620
    h0 = 942
    address = (x0 + 149, y0 + 20, w0 - 215, 84)
    u0 = x0 + 6
    v0 = y0 + 128
    scale = (w0 - 12) / 2160
    bx = u0 + 1280 * scale
    by = v0 + 49.5 * scale
    nav = (bx - 27 * scale, by - 17 * scale, 54 * scale, 34 * scale)

    def draw_web(c, pose, limits):
        c.save()
        c.clipRect(R(*limits))
        z, xx, yy = pose
        c.translate(xx, yy)
        c.scale(z, z)
        pic(c, "surround/plain.png", 0, 0, 1920, 1080)
        browser(c, x0, y0, w0, h0, t, out(t / 0.68), domain[:count])
        if 1.43 < t < 4.65 and t % 0.82 < 0.49:
            x = x0 + 190 + measure(domain[:count], 57, "Medium")
            line(c, (x, y0 + 36), (x, y0 + 93), navy, 4)
        c.save()
        c.clipRect(R(u0, v0, w0 - 12, h0 - 146))
        pic(c, "footage/home.png", u0, v0, 2160 * scale, 1212 * scale, reached)
        c.restore()
        c.restore()

    X = 502
    Y = 439
    k = 1.925
    prop(c, computer, X, Y, k, t, out(t / 0.75))
    wide = (448 * k / 1920, X - 224 * k, Y - 154 * k)
    draw_web(c, wide, (wide[1], wide[2], 448 * k, 252 * k))
    target = nav if t >= 6.51 else address
    rx, ry, rw, rh = place(wide, target)
    op = gate(t, 0.28, 0.66) * (1 - gate(t, 5.45, 5.97) + gate(t, 7.52, 8.12)) * (1 - finish)
    box(c, rx - 3, ry - 4, rw + 6, rh + 8, 4, None, alpha(white, op), 5)
    box(c, rx - 3, ry - 4, rw + 6, rh + 8, 4, None, alpha(teal, op), 3)
    small_word(c, "浏览器示意", X, 836, t - 0.46, 814, 1, 0, teal, 42)
    # Zoom and pan together, maintaining the screen aspect throughout.
    ax = 1009
    ay = 222
    aw = 836
    ah = 319
    zz = mix(0.51, 2.56, d)
    focus_x = mix(932, bx, d)
    focus_y = mix(321, by + 1, d)
    pose = (zz, ax + aw / 2 - focus_x * zz, ay + ah / 2 - focus_y * zz)
    box(c, ax - 4, ay - 4, aw + 8, ah + 8, 8, white, navy, 3.4)
    draw_web(c, pose, (ax, ay, aw, ah))
    r = place(pose, target)
    if t < 6.4:
        f = 1 - gate(t, 5.68, 6.27)
        atom(c, *r, t - 0.45, op, teal)
        if t < 2:
            guide_cursor(
                c,
                *pointer_move((1690, 488), pin(r, 0.14, 0.5), gate(t, 0.4, 1)),
                (t - 1.11) / 0.63,
                False,
                0.90,
                gate(t, 0.36, 0.65) * (1 - gate(t, 1.47, 1.86)),
            )
        hand(c, "地址栏", 1426, 141, 59, (t - 0.23) / 0.67, 789, navy, "c", f, "Bold")
        hand(c, domain, 1426, 667, 58, (t - 0.96) / 0.89, 819, ink, "c", f)
        if t >= 3.4:
            physical_key(
                c,
                1326,
                795,
                226,
                109,
                "Enter",
                gate(t, 4.68, 4.94) * (1 - gate(t, 5.27, 5.52)),
                out((t - 3.4) / 0.57) * f,
            )
            small_word(c, "回车", 1531, 812, t - 3.75, 186, f, 0, teal, 44)
    else:
        hand(c, "下载", 1426, 141, 59, (t - 6.42) / 0.67, 789, navy, "c", 1, "Bold")
        hand(c, "在网页顶部", 1426, 685, 52, (t - 6.88) / 0.78, 802, teal, "c")
        atom(c, *r, t - 7.59, op, teal)
        guide_cursor(
            c,
            *pointer_move((1737, 490), pin(r, 0.82, 0.70), gate(t, 8.23, L - 2.24)),
            (t - (L - 2.13)) / 0.69,
            False,
            1.12,
            op,
        )
        leg(
            c,
            [(943, ry + rh / 2), (972, ry + rh / 2, 976, 379, 1002, 379)],
            t,
            1.42,
            teal,
            4,
            7.64,
            1.86,
        )


def signature(c, i, t, L, cut):
    study(c, t, 3)
    k = i.ch, i.index
    # A real fragment of the public checksum in the download capture remains optional.
    tag = i.params
    if k == (3, 14):
        a = gate(t, 0.89, 3.9)
        b = gate(t, cut - 0.6, cut + 1.52)
        prop(c, page, 619 - 234 * a, 395, 1.38, t, out(t / 0.82), "ZIP", True, angle=-7 + 3 * a)
        small_word(c, "刚下载的文件", 619 - 234 * a, 730, t - 0.71, 511, 1, 0, navy, 49)
        prop(c, page, 1431, 389, 1.35, t, a, "SHA-256", False, angle=2)
        small_word(c, "官网的校验文件", 1431, 730, t - 2.9, 575, 1, 0, navy, 49)
        x1 = 614
        x2 = 1191
        for j in range(2):
            nm = "PowerShell" if not j else "官网"
            xx = 647
            yy = 339 + 136 * j
            supplied = t - 1.93 - j * 0.9
            if supplied <= 0:
                continue
            hand(c, nm, xx - 3, yy - 38, 35, supplied, 310, navy)
            for z in range(64):
                nmbr = (z * 7 + 5 + (11 if j == 1 and z == 44 else 0)) % 15
                test = gate(t, cut + 0.3, cut + 1.21) if z == 44 else 0
                h = 19 + (nmbr % 10) * 3
                box(
                    c,
                    xx + 8 * z,
                    yy - h * 0.4,
                    5.5,
                    h,
                    0.8,
                    rgb(blue, warm, test),
                    None,
                    0,
                    out((supplied - 0.31 - z * 0.018) / 0.56),
                )
        mx = 647 + 44 * 8
        if b > 0:
            box(c, mx - 12, 293, 30, 225, 10, None, warm, 4, b)
            hand(c, "有一位不同就停止", 933, 600, 48, b, 604, warm, "c")
        small_word(c, "示意    逐位核对全部 64 位", 926, 153, t - 0.74, 1100, 1, 0, navy, 55)
        return
    disallowed = k in ((3, 10), (3, 11), (12, 10), (12, 18), (11, 7), (8, 7))
    photo = k in ((13, 22), (8, 8))
    me = out(t / 1.38)
    pivot = gate(t, 0.89, 3.07)
    x = 824 - 306 * pivot
    y = 437
    if k == (5, 19):
        prop(c, page, x, y, 1.49, t, me, "JAR", False, angle=-4 + 3 * gate(t, 0.21, L - 0.33))
    elif k == (8, 14) or photo:
        prop(c, padlock, x, y, 1.66, t, me, 0 if photo else 1 - gate(t, 0.3, 2.47))
    elif k == (6, 4):
        prop(c, mobile, x, y, 1.55, t, me, "", 0, angle=-2.6)
        prop(c, shield, x, y, 0.64, t, out((t - 0.52) / 1.12), "check")
    else:
        prop(
            c,
            shield,
            x,
            y,
            1.32,
            t,
            me,
            "warning" if disallowed else "check",
            angle=3 - 5 * gate(t, 0, L),
        )
    for j, word in enumerate(tag):
        if not word:
            continue
        yy = 217 + 226 * j
        tm = t - 0.75 - (j * min(2.67, (cut - 0.1) / 1.8))
        color = warm if disallowed and (j == 2 or k in ((3, 10), (11, 7))) else teal
        if k in ((5, 19), (6, 4)):
            color = teal
        if k == (3, 11):
            color = teal
        et = out(tm / 1.05)
        curve(c, [(x + 205, 409 + j * 18), (925, 412, 817, yy, 1013, yy)], color, 3.07, et)
        dot(c, 1013, yy, 11, white, color, 4, out((tm - 0.53) / 0.65))
        hand(c, word, 1089, yy + 18, 55, (tm - 0.55) / 0.93, 743, ink, weight="Medium")
    d = gate(t, cut - 0.64, cut)
    for j, name in enumerate(i.keys):
        small_word(
            c,
            name,
            563,
            825,
            t - 0.73 if j == 0 else t - cut + 0.18,
            933,
            1 - d if j == 0 else 1,
            0,
            navy,
            47,
        )


# ADDRESS AND SECURITY
def detail_desktop(
    c, desk, k, t, shot, roi, head, foot, age, op=1, flag=0, cli=False, desk_alpha=1
):
    # The same coordinates describe the chip, the full Windows desktop, and the inset.
    from workbench import WINDOW
    from focus_map import TRACK

    file = "stills/shot-%02d-%02d.png" % k
    canvas, u, v, iw, ih = WINDOW[file]
    assert canvas == "surround/" + desk + ".png"
    x = 493
    y = 447
    s = 1.879
    prop(c, computer, x, y, s, t, out(t / 0.77) * desk_alpha)
    pc_baseline(c, x, y, s, desk, gate(t, 0.25, 0.85) * desk_alpha)
    if op <= 0.0001:
        return
    bx = 1025
    bw = 793
    z = bw / roi[2]
    bh = roi[3] * z
    by = 426 - bh / 2
    assert bh <= 495, (shot, roi, bh)
    box(c, bx - 6, by - 6, bw + 12, bh + 12, 10, alpha(white, op), alpha(mid, op), 3.5)
    pic(c, file, bx, by, bw, bh, op, roi)
    sel = (
        (lambda *r: menu_rect("exit", *r))
        if shot == "exit"
        else (lambda *r: hmcl_settings(*r))
        if shot == "hm"
        else (lambda *r: anchored(k, flag, *r))
    )
    a = s * 448 / 1920
    r = sel(x - s * 224 + u * a, y - s * 154 + v * a, iw * a, ih * a)
    xx, yy, ww, hh = r
    phase = gate(age, 0.13, 0.73) * op
    if shot == "hm":
        phase *= 1 - gate(age, 2.86, 3.52)
    if phase > 0.001:
        box(c, xx - 2, yy - 2, ww + 4, hh + 4, 3, None, alpha(white, phase), 5)
        box(c, xx - 2, yy - 2, ww + 4, hh + 4, 3, None, alpha(teal, phase), 3)
    qr = sel(bx - roi[0] * z, by - roi[1] * z, iw * z, ih * z)
    assert min(qr[0] - bx, qr[1] - by, bx + bw - qr[0] - qr[2], by + bh - qr[1] - qr[3]) >= 0, (
        k,
        roi,
        qr,
    )
    atom(c, *qr, age - 0.08, phase, teal)
    leg(
        c,
        [(947, yy + hh * 0.5), (983, yy + hh * 0.5, 979, by + bh * 0.5, 1016, by + bh * 0.5)],
        age,
        0.74,
        alpha(teal, op),
        4.4,
        0.05,
        0.88,
    )
    hand(c, head, bx + bw * 0.5, 124, 58, age / 0.71, 848, navy, "c", op, "Bold")
    hand(c, foot, bx + bw * 0.5, 780, 46, (age - 0.16) / 0.75, 840, teal, "c", op)
    if cli:
        guide_cursor(
            c,
            *pointer_move((bx + bw - 35, by + bh - 24), pin(qr, 0.86, 0.69), gate(age, 0.27, 1.68)),
            (age - 1.73) / 0.75,
            False,
            1.1,
            op * gate(age, 0.3, 0.82) * (1 - gate(age, 2.89, 3.59)),
        )


def in_world(pl, c, t):
    k = pl.k
    i = pl.i
    L = i.frames / 60
    cut = i.local[1] / 60
    if k == (5, 22):
        study(c, t, 1)
        turn = cut - 0.27
        if t < turn:
            detail_desktop(
                c,
                "neo4",
                (4, 21),
                t,
                "ver",
                (0, 337, 337, 177),
                "主菜单左下角",
                "核对 Motiquies 3.5.0",
                t - 0.9,
                gate(t, 0.7, 1.17) * (1 - gate(t, turn - 0.38, turn)),
            )
        else:
            detail_desktop(
                c,
                "neo4",
                (4, 21),
                t,
                "join",
                (0, 192, 420, 226),
                "选择线路",
                "电脑可跳到  " + pl.marks[7],
                t - turn,
                gate(t, turn, turn + 0.41),
                1,
            )
        return False
    if k == (8, 16):
        return exitlogin(pl, c, t, L, cut)
    return walk_in(pl, c, t, L, cut)


# MATCH TO GAME
def horizontal(c, xx, yy, W0, H0, v, slim=False):
    # 19.5:9 display, same sensor, side keys and gesture bar in both orientations.
    q = out(v)
    r = W0 * 0.079
    border = W0 * 0.035
    x = xx - W0 * 0.5
    y = yy - H0 * 0.5
    box(c, x - border, y - border, W0 + 2 * border, H0 + 2 * border, r + border, ice, blue, 4.4, q)
    box(c, x, y, W0, H0, r, white, navy, 3.4, q)
    box(c, xx - W0 * 0.11, y + W0 * 0.053, W0 * 0.22, W0 * 0.016, 5, navy, None, 0, q)
    box(c, xx - W0 * 0.16, y + H0 - W0 * 0.065, W0 * 0.32, W0 * 0.014, 6, navy, None, 0, q)
    for top, ht in ((0.22, 0.09), (0.347, 0.06)):
        line(
            c,
            (x + W0 + border + 2, y + H0 * top),
            (x + W0 + border + 2, y + H0 * (top + ht)),
            blue,
            4.4,
            q,
        )


def turn_phone(c, i, t, L):
    study(c, t, 2)
    phase = gate(t, 1.88, 4.28)
    gain = gate(t, 3.94, 6.03)
    h = mix(732, 1482, gain)
    w = h * 6 / 13
    x = mix(618, 960, phase)
    y = mix(447, 479, gain)
    c.save()
    c.translate(x, y)
    c.rotate(phase * 90)
    horizontal(c, 0, 0, w, h, out(t / 0.98))
    c.rotate(-90)
    # The browser remains proportionate even while the handset turns.
    pic(
        c,
        "stills/shot-06-01.png",
        -h * 0.438,
        -h * 0.876 * 0.15,
        h * 0.876,
        h * 0.876 * 0.30,
        gate(t, 2.94, 4.5),
    )
    c.restore()
    if t < 2.84:
        v = 1 - gate(t, 1.91, 2.78)
        pts = [(846, 191), (964, 208, 999, 256, 1021, 343)]
        leg(c, pts, t, 0.79, teal, 6, 0.68, 0.52)
        label(
            c,
            (821, 405),
            (1402, 388),
            "横过来",
            "先看完整的手机画面",
            t - 0.53,
            640,
            64,
            0,
            False,
            v,
        )
    small_word(c, "安卓安装    模拟器演示", 960, 68, t - 4.06, 1070, gain, 0, teal, 42)


def android_install(c, i, t, cut, L):
    study(c, t, 0)
    install = i.index == 5
    x = 703 - 105 * gate(t, 0.58, L - 0.8)
    y = 461
    horizontal(c, x, y, 360, 780, out(t / 1.08))
    # Anonymous diagram. Actual Android file managers vary by manufacturer.
    line(c, (x - 156, 243), (x + 156, 243), mid, 2.8, out((t - 0.3) / 0.95))
    if not install:
        hand(c, "文件管理", x, 191, 42, (t - 0.29) / 0.78, 304, navy, "c", 1 - gate(t, 3.04, 3.48))
        hand(c, "操作示意", x, 228, 25, t - 0.76, 304, teal, "c", 1 - gate(t, 3.04, 3.48))
    on = 0.28 if install else 3.47
    hand(c, "下载", x, 184, 43, (t - on) / 0.73, 312, navy, "c")
    hand(c, "Download", x, 222, 30, (t - on - 0.11) / 0.76, 312, teal, "c")
    choose = gate(t, 2.98, 4.09) if not install else 1
    if choose < 1:
        prop(c, folder, x - 86, 357, 0.288, t, out((t - 0.82) / 0.75) * (1 - choose), "")
        hand(c, "下载", x - 9, 374, 42, t - 1.24, 152, navy, "l", 1 - choose)
        finger(
            c, x + 68, 380 + 722 * (1 - gate(t, 1.65, 2.82)) + 729 * gate(t, 3.03, 4), 1, 0.72, 1
        )
        label(
            c,
            (x + 143, 358),
            (1368, 366),
            "下载",
            "也可能显示 Download",
            t - 0.76,
            707,
            65,
            0,
            False,
            1 - choose,
        )
    if choose > 0:
        for j, name in enumerate(["Zalith 2", "渲染器", "标准整合包"]):
            y0 = 338 + j * 168
            tag = "APK" if j < 2 else "ZIP"
            tm = t - on - j * 0.16
            prop(c, page, x - 105, y0, 0.245, t, out(tm / 0.66) * choose, tag, tag == "ZIP")
            hand(c, name, x - 52, y0 + 1, 36, tm, 193, ink, "l", choose)
            hand(c, tag, x - 52, y0 + 42, 29, tm - 0.06, 128, teal, "l", choose)
            if j < 2:
                line(c, (x - 152, y0 + 82), (x + 152, y0 + 82), mid, 2.6, out(tm / 0.72))
            if install and j < 2:
                st = (2.33, 7.39)[j]
                checkmark(c, x + 116, y0 + 14, 17, out((t - st) / 0.81), teal, 5.3)
        if not install:
            atom(c, x - 158, 273, 316, 130, t - 4.82, gate(t, 5.09, 6.33), teal)
            label(c, (x + 158, 338), (1372, 337), "先选 Zalith", "启动器 APK", t - 4.54, 643, 65)
            small_word(c, "常见架构    arm64-v8a", 1354, 646, t - cut - 0.41, 733, 1, 0, teal, 47)
            finger(
                c,
                x + 102,
                366 + 746 * (1 - gate(t, 6.14, 7.32)) + 744 * gate(t, 7.69, 8.94),
                1,
                0.74,
                1,
            )
        else:
            atom(
                c,
                x - 158,
                273,
                316,
                130,
                t - 0.59,
                gate(t, 0.79, 1.53) * (1 - gate(t, 4.48, 5.28)),
                teal,
            )
            atom(
                c,
                x - 158,
                441,
                316,
                130,
                t - 5.12,
                gate(t, 5.12, 5.74) * (1 - gate(t, 9.48, 10.42)),
                teal,
            )
            label(
                c,
                (x + 158, 338),
                (1332, 292),
                "装好启动器",
                "先点「完成」",
                t - 1.56,
                720,
                63,
                0,
                False,
                1 - gate(t, 4.48, 5.28),
            )
            label(
                c, (x + 158, 506), (1332, 493), "再装渲染器", "可能没有桌面图标", t - 5.64, 701, 63
            )
            if t > 9.49:
                checkmark(c, 1062, 762, 31, out((t - 9.54) / 0.63), teal, 6)
                hand(c, "回到 Zalith 2", 1153, 785, 55, (t - 9.83) / 0.94, 566, navy)
            for at, py in ((1.45, 338), (6.47, 506)):
                if at - 0.63 < t < at + 1.61:
                    finger(
                        c,
                        x + 95,
                        py
                        + 27
                        + 758 * (1 - gate(t, at - 0.63, at + 0.36))
                        + 758 * gate(t, at + 0.65, at + 1.53),
                        1,
                        0.73,
                        1,
                    )


# TABLET
from plates import rack, eye


def getpath(pts, fraction):
    track = sk.PathMeasure(path(pts), False)
    p = track.getPosTan(track.getLength() * sat(fraction))[0]
    return p.x(), p.y()


def shuttle(c, pts, t, duration, col=teal, q=1, width=4, delay=0, dots=2):
    if t <= delay:
        return
    grown = out((t - delay) / duration)
    curve(c, pts, alpha(col, q), width, grown)
    for j in range(dots):
        k = ((t - delay) * 0.32 + j / dots) % 1
        if k >= grown:
            continue
        x, y = getpath(pts, k)
        dot(c, x, y, 10, white, col, 4, gate(k, 0, 0.12) * (1 - gate(k, 0.86, 1)) * q)


def traveller(c, pts, z, t, sc=1, flip=False, txt=""):
    if z <= 0 or z >= 1:
        return
    cx, cy = getpath(pts, z)
    q = gate(z, 0, 0.15) * (1 - gate(z, 0.87, 1))
    c.save()
    c.translate(cx, cy)
    c.rotate((-6 if not flip else 6) * cos(pi * z))
    c.scale(sc, sc)
    w = 101 if not txt else 168
    h = 65
    box(c, -w, -h, w * 2, h * 2, 11, white, teal, 4, q)
    curve(c, [(-w, -h + 6), (0, h * 0.19), (w, -h + 6)], teal, 4, q)
    if txt:
        hand(c, txt, 0, 49, 31, 1, 305, ink, "c", q)
    c.restore()


def networks(pl, c, t, L, split):
    i = pl.i
    k = pl.k
    study(c, t, 1)
    issue = k in ((7, 9), (12, 3), (12, 11), (13, 14))
    phone = k in ((12, 11),)
    v = out(t / 0.92)
    head = gate(t, 0.77, 3.26)
    xc = 665 - 253 * head
    pivot = gate(t, split - 1.04, split + 0.85) if i.index > 0 else gate(t, 2, 4)
    prop(c, rack, 1486, 466, 1.37, t, gate(t, 0.33, 1.73))
    if phone:
        prop(c, mobile, xc, 461, 1.42, t, v, "安卓", 0)
    else:
        sx = xc - 67 if k == (7, 0) else xc
        prop(c, computer, sx, 465, 1.14, t, v)
        if k in ((7, 0), (7, 9)):
            pc_baseline(c, sx, 465, 1.14, "neo4", gate(t, 0.48, 1.36))
        elif k == (13, 14):
            prop(c, blocks, xc, 430, 0.51, t, out((t - 0.46) / 1.37), "")
        elif k == (12, 3):
            small_word(c, "启动器", xc, 464, t - 0.63, 418, 1, 0, navy, 56)
        if k == (7, 0):
            prop(c, mobile, xc + 287, 565, 0.442, t, gate(t, 0.64, 1.57), "", 0)
    if k == (7, 0):
        for j in range(2):
            d = -1 if j == 0 else 1
            pts = [
                (xc + 352, 421 + j * 89),
                (903, 380 + d * 212, 1097, 393 + d * 207, 1265, 397 + j * 74),
            ]
            shuttle(c, pts, t, 1.86, teal if j == 1 else blue, 1, 4, 1.29 + 0.36 * j, 2)
        hand(c, "同一个世界", 1488, 807, 58, t - 2.58, 670, ink, "c")
        hand(c, "电脑或手机", 433, 821, 58, t - 1.47, 682, ink, "c")
        hand(c, "选择线路", 958, 149, 74, t - 0.94, 792, navy, "c", 1, "Bold")
    elif k == (7, 9):
        sm = gate(t, 2.67, 5.075)
        curve(
            c,
            [(658, 359), (819, 227, 913, 265, 958, 265)],
            alpha(blue, 1 - 0.65 * sm),
            4,
            out((t - 1.04) / 1.24),
        )
        x, y = 956, 267
        for j in (-26, 26):
            line(c, (x - 26, y - j), (x + 26, y + j), warm, 6, out((t - 1.99) / 0.65))
        smt = gate(t, 3.4, 4.94)
        small_word(c, "超时", 945, 196, t - 1.86, 272, 1, 0, warm, 50)
        shuttle(c, [(663, 526), (841, 662, 1156, 619, 1269, 471)], t, 1.41, teal, 1, 5, 2.86)
        small_word(c, "换条线路再连", 930, 769, t - 3.66, 640, 1, 0, teal, 55)
        small_word(c, "只换线路", 431, 791, t - 1.31, 588, 1 - pivot, 0, navy, 52)
        small_word(c, "玩家名不变", 431, 791, t - split + 0.21, 588, 1, 0, navy, 53)
        small_word(c, "同一个世界", 1480, 791, t - 1.37, 569, 1, 0, navy, 50)
        if t >= split - 0.2:
            small_word(
                c, "出现绑定指令，已经连上了", 971, 118, t - split + 0.09, 1320, 1, 0, teal, 51
            )
    elif k == (13, 14):
        # Demonstrate a rubber-banding packet separately from a graphics hitch.
        op = gate(t, 0.8, 1.55)
        move = gate(t, 2.11, 3.66) * (1 - gate(t, 4.45, 4.96))
        pts = [(697, 429), (891, 368, 1148, 424, 1260, 429)]
        curve(c, pts, teal, 3, op)
        px, py = getpath(pts, move * 0.77)
        box(c, px - 19, py - 19, 38, 38, 6, ice, navy, 4, op)
        small_word(c, "转动视角不连贯", 431, 802, t - 1.09, 684, 1, 0, navy, 53)
        small_word(c, "放好的方块弹回来", 1480, 802, t - 3.67, 684, 1, 0, navy, 53)
        small_word(c, "客户端帧率", 432, 164, t - 1.24, 598)
        small_word(c, "网络或服务器", 1500, 164, t - 4.01, 686)
        small_word(c, "多人同时异常", 967, 307, t - split + 0.26, 626, 1, 0, teal, 47)
    else:
        n0 = 693 if not phone else xc + 203
        for j, cap in enumerate(
            ("游戏文件", "NeoForge", "模组") if not phone else ("下载地址", "错误提示", "文件名")
        ):
            py = 288 + 157 * j
            seed = t - 0.95 - 1.21 * j
            line(c, (n0, py), (1235, py), mid, 2, out(seed / 1.03))
            hand(c, cap, 963, py - 21, 45, seed / 0.8, 400, navy, "c")
            if seed > 0.41:
                a = gate(seed, 0.4, 2.13)
                dot(c, mix(1208, n0, a), py, 8, teal)
        crossnotes(c, i, t, split, 817)


def folks(c, x, y, scale, t):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    for z in (0, 2, 1):
        cx = (z - 1) * 91
        dy = 0 if z == 1 else -36
        q = out((t - z * 0.17) / 0.78)
        dot(c, cx, dy - 54, 36, white, navy, 3.3, q)
        form(
            c,
            [
                (cx - 68, dy + 88),
                (cx - 67, dy + 16, cx - 46, dy, cx, dy),
                (cx + 55, dy, cx + 65, dy + 19, cx + 67, dy + 88),
            ],
            ice if z != 1 else 0xFFBCE8EA,
            navy,
            3.3,
            q,
        )
    c.restore()


def admissions(c, i, t, cut, L):
    study(c, t, 1)
    z = gate(t, 1.57, 4.2)
    x = 748 - 349 * z
    folks(c, x, 475, 1.3, t)
    small_word(c, "QQ 门户群", x, 752, t - 0.68, 529, 1, 0, ink, 57)
    leg(c, [(579, 444), (871, 350, 872, 429, 930, 446)], t, 1.44, teal, 5, 1.81, 0.82)
    prop(c, page, 954, 440, 0.98, t, gate(t, 2.2, 3.47), "入群问卷", False)
    small_word(c, "公告里打开", 968, 748, t - 3.13, 537, 1, 0, navy, 51)
    checkmark(c, 1041, 557, 45, gate(t, cut - 0.57, cut + 0.44), teal, 8)
    leg(c, [(1059, 458), (1210, 344, 1325, 467, 1450, 432)], t, 1.51, teal, 5, cut - 0.48, 0.98)
    folks(c, 1513, 476, 1.29, t - cut - 0.94)
    small_word(c, "QQ 正式群", 1513, 741, t - cut - 1.17, 621, 1, 0, teal, 57)
    n = gate(t, cut - 0.4, cut + 0.24)
    small_word(c, "从群公告找问卷", 967, 185, t - 1.03, 1083, 1 - n, 0, navy, 52)
    small_word(c, "读完规则，同意后进入正式群", 970, 185, t - cut + 0.25, 1171, 1, 0, navy, 52)


# LINE-OF-SIGHT
def identities(c, i, t, cut, L):
    study(c, t, 2)
    # Compare the filled example against its own instance button in the same image.
    if t < 4.73:
        detail_desktop(
            c,
            "nickname",
            (4, 15),
            t,
            "name",
            (0, 175, 356, 190),
            "玩家名",
            "这里的玩家叫 DemoPilot",
            t - 0.97,
            gate(t, 0.91, 1.26) * (1 - gate(t, 4.31, 4.73)),
        )
    elif t < cut:
        detail_desktop(
            c,
            "nickname",
            (4, 15),
            t,
            "instance",
            (0, 317, 355, 197),
            "实例名",
            "这里显示安装的整合包名称",
            t - 4.73,
            gate(t, 4.73, 5.13) * (1 - gate(t, cut - 0.42, cut)),
            1,
        )
    else:
        detail_desktop(
            c,
            "nickname",
            (4, 15),
            t,
            "return",
            (0, 175, 356, 190),
            "用原来的玩家名",
            "大小写也保持一致",
            t - cut,
            gate(t, cut, cut + 0.47),
        )


def pc_frame(c, x, y, k, name, q=1):
    realclip(c, name, x - 224 * k, y - 154 * k, 448 * k, 252 * k, q)


def device_pair(c, i, t, L, cut):
    k = i.ch, i.index
    study(c, t, 1)
    a = out(t / 0.91)
    b = gate(t, cut - 0.92, cut + 0.98) if i.index else gate(t, 2.44, 4.11)
    x = 732 - 236 * gate(t, 0.11, 3.21)
    y = 421
    if k in ((8, 0), (8, 6), (10, 19)):
        mapcase = k == (10, 19)
        z = gate(t, 0.74, 2.14)
        prop(c, computer, 1426, 429, 1.72, t, z)
        c.save()
        c.translate(x, 415)
        c.scale(0.805, 0.805)
        c.translate(-x, -415)
        prop(c, mobile, x, 415, 1.48, t, a, "", 0)
        prop(c, padlock, 1440, 371, 0.69, t, out((t - 1.76) / 1.04), 0) if k == (8, 0) else None
        if k == (8, 0):
            folks(c, x, 416, 0.61, t - 0.47)
            small_word(c, "QQ 正式群", x, 283, t - 0.89, 244, 1, -1, navy, 36)
            small_word(c, "或 Discord", x, 581, t - 1.21, 241, 1, -1, navy, 36)
            c.restore()
            small_word(c, "群里绑定", x, 788, t - 0.86, 689, 1, 0, navy, 62)
            small_word(c, "游戏内设密或登录", 1416, 788, t - 2.62, 803, 1, 0, navy, 62)
            line(c, (856, 236), (856, 631), mid, 2.6, out((t - 2.16) / 1.41))
            return
        if mapcase:
            prop(c, padlock, x, 418, 0.59, t, gate(t, 0.62, 1.41), 0)
            small_word(c, "原绑定账号", x, 251, t - 0.38, 235, 1, 0, navy, 38)
            c.restore()
            small_word(c, "私聊机器人", x, 788, t - 0.77, 632, 1, 0, navy, 57)
            small_word(c, "地图预载", 1426, 788, t - 1.42, 644, 1, 0, navy, 56)
            pc_frame(c, 1426, 429, 1.72, "stills/shot-10-01.png", gate(t, 1.69, 2.62))
            hand(c, "两分钟内回到游戏", 1186, 93, 49, (t - cut + 0.21) / 0.87, 1216, teal, "c")
        else:
            checkmark(c, x, 413, 58, out((t - 0.91) / 0.93), teal, 9)
            small_word(c, "绑定成功", x, 579, t - 1.62, 211, 1, -1, teal, 40)
            c.restore()
            pc_frame(c, 1426, 429, 1.72, "stills/shot-07-05.png", gate(t, 2.07, 2.89))
            small_word(c, "等待机器人确认", x, 802, t - 0.82, 623, 1, 0, navy, 56)
            small_word(c, "同名重新连接", 1423, 799, t - 3.21, 678, 1, 0, navy, 57)
            hand(
                c,
                "游戏被关了，就重新打开同一个实例",
                1000,
                88,
                50,
                (t - cut + 0.01) / 0.85,
                1451,
                teal,
                "c",
            )
        pts = [(x + 138, 463), (728, 344, 865, 351, 994, 395)]
        leg(c, pts, t, 1.25, teal, 3.72, 2.11, 2.01)
        traveller(c, pts, gate(t, 2.49, 4.09), t, 0.58)
    elif k == (8, 15):
        prop(c, padlock, x, 459, 1.52, t, a, gate(t, 0.73, 2.45))
        prop(c, padlock, 1414, 455, 1.51, t, gate(t, cut - 2.46, cut - 0.65), 0)
        small_word(c, "已有本服密码", x, 86, t - 0.57, 679, 1, 0, navy, 59)
        small_word(c, "可尝试同名离线登录", x, 801, t - 1.93, 750, 1, 0, teal, 50)
        small_word(c, "没有本服密码", 1414, 86, t - cut + 1.58, 673, 1, 0, navy, 59)
        small_word(c, "仍要先验证正版", 1414, 801, t - cut + 0.19, 765, 1, 0, warm, 51)
        line(c, (935, 241), (935, 622), mid, 3, out((t - cut + 2.13) / 1.09))
    else:
        # Two ways of obtaining a local log.
        for j, nm in enumerate(("HMCL", "Prism")):
            z = t - (cut - 2.34 if j else 0)
            cx = x if j == 0 else 1429
            if z < 0:
                continue
            prop(c, computer, cx, 451, 1.41, z, out(z / 0.94), nm, 0)
            small_word(
                c,
                ("在报错详情里导出", "保存本次控制台日志")[j],
                cx,
                792,
                z - 0.92,
                777,
                1,
                0,
                navy,
                54,
            )
            prop(
                c,
                page,
                cx + 271,
                593 - 68 * gate(z, 1.68, 4.58),
                0.65,
                z,
                out((z - 1.63) / 1.04),
                "LOG",
                False,
                angle=6,
            )


# GROUP AND WORLD
def prompt_take(pl, c, t, L, cut):
    i = pl.i
    k = pl.k
    name, cmd, cap = i.params
    tech = i.ch == 13
    auth = k in ((8, 11), (8, 13))
    group = k == (8, 3)
    office = i.ch == 11
    study(c, t, 3 if office or tech else 1)
    # Commands are typed in the same line seen by the player. Examples never expose a real user.
    q = out(t / 1.09)
    age0 = 1.59
    done = max(3.58, min(cut - 1.4, 6.86))
    if k in ((13, 20), (13, 21)):
        age0 = 0.41
        done = 3.94
    if group:
        specs = [
            ("/mc", 2.41, "英文斜杠开头"),
            ("bind", 4.52, "空一格再打 bind"),
            ("123456", 6.41, "用你自己的六位数字"),
        ]
    elif auth:
        specs = (
            [
                ("/register", 2.55, "首次注册"),
                ("<新密码>", 4.38, "输入本服专用的新密码"),
                ("<重复新密码>", 6.18, "同一个密码再输一遍"),
            ]
            if i.index == 11
            else [("/login", 2.24, "已注册"), ("<本服密码>", 4.71, "输入本服专用密码")]
        )
        done = specs[-1][1]
    else:
        specs = None
    if group:
        hand(c, "只在绑定位置发送", 960, 157, 72, (t - 0.21) / 1.04, 1206, ink, "c", 1, "Bold")
        small_word(
            c, "QQ 正式群    或    Discord 的 #bot-calls", 960, 261, t - 0.65, 1437, 1, 0, teal, 50
        )
        marker = "绑定格式示例"
    elif auth:
        hand(c, "只在游戏内输入", 960, 157, 72, (t - 0.1) / 1.04, 1212, ink, "c", 1, "Bold")
        small_word(c, "打字前关掉直播和录屏", 960, 261, t - 0.52, 1465, 1, 0, warm, 52)
        marker = "游戏聊天    格式示例"
    elif tech:
        hand(
            c,
            (
                "开始手动采样"
                if i.index == 19
                else "停止并保存"
                if i.index == 20
                else "放弃这次采样"
            ),
            952,
            158,
            70,
            (t - 0.1) / 0.96,
            1298,
            navy,
            "c",
            1,
            "Bold",
        )
        small_word(c, "可选    在游戏里按 T", 960, 264, t - 0.62, 1476, 1, 0, teal, 48)
        marker = "游戏内聊天"
    else:
        hand(c, "检查旧实例", 960, 157, 71, t - 0.14, 1108, ink, "c", 1, "Bold")
        small_word(c, "在脚本所在文件夹打开 PowerShell", 960, 261, t - 0.66, 1478, 1, 0, teal, 50)
        marker = "只做检查"
    dark = tech or auth or office
    col = white if dark else ink
    bg = 0xFF163456 if dark else white
    accent = 0xFFB5F8E3 if dark else teal
    box(c, 119, 356, 1682, 236, 19, bg, blue, 3, q)
    hand(c, marker, 177, 419, 38, (t - 0.54) / 0.77, 976, accent)
    size = min(74, 74 * 1499 / max(1, measure(cmd, 74, "Medium")))
    startX = 178
    yy = 530
    if specs:
        completed = 0
        previous = 1.19
        xx = startX
        for j, (part, when, hintmsg) in enumerate(specs):
            if t >= previous:
                gloss = gate(t, previous - 0.036, previous + 0.17)
                if j:
                    dx = measure(" ", size, "Medium")
                    # A subtle baseline makes spaces visible without inserting punctuation into the command.
                    if t < when + 0.54 and t > previous + 0.03:
                        cx = xx + dx * 0.5
                        arrow(
                            c,
                            cx,
                            yy + 53,
                            cx,
                            yy + 23,
                            alpha(amber if dark else teal, gloss),
                            3.3,
                            1,
                            9,
                        )
                    xx += dx
                duration = when - previous
                appear = min(1, (t - previous) / max(0.35, duration - 0.23))
                count = int(round(appear * len(part)))
                tx(c, part[:count], xx, yy, size, col if j == 0 else accent, "Medium")
                xx += measure(part[:count], size, "Medium")
                if t < when and t % 0.78 < 0.46:
                    line(c, (xx + 2, yy - size * 0.82), (xx + 2, yy + 6), accent, 3)
                if t < when + 1.11 and j == len(specs) - 1 and group:
                    hand(c, "示例数字", 1473, 420, 39, (t - previous) / 0.37, 274, teal, "c")
                completed = j
            previous = when
        tip = specs[completed][2]
        fromt = specs[completed - 1][1] if completed else 1.27
        small_word(
            c,
            tip,
            737,
            768,
            t - fromt + 0.24,
            1123,
            1 - gate(t, cut - 0.35, cut + 0.15),
            0,
            teal,
            56,
        )
        if auth and t > cut - 0.21:
            small_word(c, "连同尖括号一起换成密码", 741, 729, t - cut + 0.21, 1125, 1, 0, ink, 54)
            small_word(c, "不要把这行发到群里", 741, 829, t - cut - 0.19, 1105, 1, 0, warm, 47)
        elif group:
            small_word(
                c, "示例 123456 要换成自己的验证码", 760, 765, t - cut + 0.19, 1209, 1, 0, navy, 49
            )
    else:
        if tech and i.index > 19:
            n0 = len("/sparkc profiler ")
        else:
            n0 = 0
        count = n0 + round(sat((t - age0) / (done - age0)) * (len(cmd) - n0))
        words = cmd[:count]
        if tech:
            if len(words) > len("/sparkc profiler "):
                bindex = cmd.index(" ", 17) if " " in cmd[17:] else len(cmd)
                w1 = words[:17]
                w2 = words[17:bindex]
                w3 = words[bindex:]
                for arg, c0 in ((w1, col), (w2, accent), (w3, col)):
                    tx(c, arg, startX, yy, size, c0, "Medium")
                    startX += measure(arg, size, "Medium")
            else:
                tx(c, words, startX, yy, size, col, "Medium")
                startX += measure(words, size, "Medium")
        else:
            tx(c, words, startX, yy, size, col, "Medium")
            startX += measure(words, size, "Medium")
        if t > age0 and t < done + 0.64 and t % 0.87 < 0.47:
            line(c, (startX + 5, yy - size * 0.83), (startX + 5, yy + 5), accent, 3.2)
        small_word(
            c, i.keys[0], 718, 757, t - 0.92, 1153, 1 - gate(t, cut - 0.42, cut - 0.05), 0, navy, 53
        )
        small_word(c, i.keys[-1], 719, 757, t - cut + 0.14, 1181, 1, 0, teal, 51)
    at = done + 0.47 if not group else cut + 2.56
    if auth:
        at = cut + 1.85
    if tech or office:
        at = done + 1.13
    physical_key(
        c,
        1597,
        749,
        277,
        141,
        "Enter",
        gate(t, at, at + 0.28) * (1 - gate(t, at + 0.82, at + 1.19)),
        out((t - at + 1.61) / 0.85),
    )


def paste_phone(c, i, t, L, cut):
    study(c, t, 2)
    x = 708 - 131 * gate(t, 0.38, 3.09)
    y = 461
    horizontal(c, x, y, 360, 780, out(t / 1.09))
    line(c, (x - 153, 246), (x + 153, 246), mid, 2.75, out((t - 0.33) / 1.14))
    hand(c, "群里绑定", x, 184, 44, (t - 0.32) / 0.89, 296, ink, "c")
    hand(c, "操作示意", x, 224, 29, (t - 0.59) / 0.71, 296, teal, "c")
    q = gate(t, 0.62, 1.55)
    box(c, x - 155, 679, 310, 92, 18, pale, mid, 3.2, q)
    v = gate(t, 1.26, 2.48)
    a = 1 - gate(t, 5.09, 6.21)
    if a > 0:
        yy = 716 + 497 * (1 - v) + 546 * (1 - a)
        finger(c, x + 31 - 23 * gate(t, 4.09, 4.58), yy - 139 * gate(t, 4.27, 4.81), 1, 0.76, 1)
        if v >= 0.93:
            dot(
                c,
                x + 31,
                725,
                48 * gate(t, 2.43, 3.51),
                None,
                alpha(teal, 1 - gate(t, 3.31, 3.92)),
                4.2,
            )
    box(c, x - 89, 522, 178, 88, 17, navy, None, 0, gate(t, 3.43, 3.92) * (1 - gate(t, 4.99, 5.23)))
    hand(c, "粘贴", x, 582, 45, (t - 3.46) / 0.57, 152, white, "c", 1 - gate(t, 4.92, 5.17))
    hand(c, "/mc bind 123456", x, 737, 34, (t - 5.93) / 0.55, 287, ink, "c")
    small_word(c, "示例数字", x, 451, t - 6.22, 270, 1, 0, teal, 36)
    small_word(c, "123456", x, 389, t - 6.13, 273, 1, 0, navy, 61)
    label(
        c,
        (x + 155, 725),
        (1355, 358),
        "长按输入框",
        "点「粘贴」",
        t - 1.13,
        623,
        65,
        0,
        False,
        1 - gate(t, cut - 0.57, cut + 0.22),
    )
    if t > cut + 0.12:
        small_word(c, "核对自己的验证码", 1314, 374, t - cut - 0.12, 841, 1, 0, navy, 65)
        small_word(c, "再发到绑定位置", 1314, 491, t - cut - 0.38, 725, 1, 0, teal, 49)


# CHAT DEMO
def exitlogin(pl, c, t, L, cut):
    # A tiny mock landscape responds to the key, followed by an illustration of the timeout.
    study(c, t, 2)
    u = gate(t, 0.28, 2.4)
    clock = gate(t, cut - 0.79, cut + 1.07)
    props = 1 - clock
    mx = 879 - 246 * u
    if props:
        prop(c, computer, mx, 443, 1.91, t, out(t / 0.91) * props)
        w = 448 * 1.91
        h = w * 9 / 16
        x = mx - w * 0.5
        y = 443 - 154 * 1.91
        v = pl.vid("footage/coast-44.mp4")
        fr = min(v.n - 1, max(0, int((t - 2.09) * 60)))
        pic(c, v(fr), x, y, w, h, gate(t, 0.45, 1.13) * props)
        physical_key(
            c,
            1476,
            478,
            196,
            179,
            "W",
            gate(t, 1.86, 2.11) * (1 - gate(t, 5.84, 6.12)),
            out((t - 0.93) / 0.78) * props,
        )
        hand(c, "试着前进", 1481, 300, 57, (t - 1.12) / 0.91, 561, navy, "c", props)
        small_word(c, "安卓用方向键", 1483, 730, t - 3.41, 624, props)
    if clock:
        s = t - cut + 0.79
        cx = 634
        dot(c, cx, 440, 261, white, blue, 4, clock)
        for j in range(12):
            a = j * pi / 6
            line(
                c,
                (cx + sin(a) * 217, 440 - cos(a) * 217),
                (cx + sin(a) * 234, 440 - cos(a) * 234),
                teal,
                4,
                clock,
            )
        a = gate(s, 0.22, 2.21) * pi / 6
        line(c, (cx, 440), (cx + sin(a) * 178, 440 - cos(a) * 178), teal, 7, clock)
        line(c, (cx, 440), (cx - 110, 390), navy, 9, clock)
        dot(c, cx, 440, 9, navy, None, 0, clock)
        hand(c, "五分钟", cx, 577, 54, s - 0.29, 450, ink, "c")
        label(c, (cx + 210, 316), (1370, 332), "超时就重连", "重新选择线路", s - 0.58, 611, 61)
        label(c, (cx + 200, 589), (1381, 628), "忘记密码", "按群公告联系管理员", s - 2, 742, 60)
    return False


def paper_help(c, i, t, cut, L):
    study(c, t, 1)
    x = 609 - 139 * gate(t, 0.43, 3.48)
    prop(
        c,
        page,
        x,
        449,
        1.79,
        t,
        out(t / 1.27),
        "",
        False,
        angle=-3.41 + 2.39 * gate(t, 0.5, L - 0.48),
    )
    z = gate(t, cut - 0.74, cut + 1.22)
    if i.ch == 8:
        hand(c, "求助", x - 53, 344, 68, (t - 0.58) / 0.82, 232, navy, "c")
        name = "先确认玩家名"
        more = "机器人显示已绑定时"
        if t < cut + 1.15:
            label(c, (x + 186, 468), (1270, 444), name, more, t - 0.8, 698, 67, 0, False, 1 - z)
        for j, word in enumerate(["遇到问题的时间", "玩家名和线路", "打码后的报错截图"]):
            tm = t - cut + 0.59 - j * 0.73
            y = 242 + 213 * j
            curve(
                c, [(x + 186, 415 + 50 * j), (895, 454, 822, y, 1024, y)], teal, 3, out(tm / 1.25)
            )
            hand(c, word, 1085, y + 25, 57, (tm - 0.45) / 0.89, 719, ink)
        return
    log_draw(c, i, t, cut, L, x, z)


# ENTRY TIMEOUT
def halo(c, x, y, w, col):
    for z in (1, 0.77):
        haze(c, x, y, w * z, 147 * z, col, 0.89)


def walk_in(pl, c, t, L, cut):
    # One uninterrupted pass at native speed. The view stops when the demonstration key is released.
    opening = pl.i.index == 0
    start = pl.groups[9][0].frames / 60
    absolute = t if opening else start + t
    roll = pl.vid("footage/coast-5.mp4")
    f = round(absolute * 60)
    cur = roll(f)
    pic(c, cur, 0, 0, W, H)
    if opening:
        a = gate(t, 0.6, 2.5) * (1 - gate(t, L - 1.55, L - 0.22))
        if a:
            haze(c, 471, 234, 687, 193, 0xFF0B2336, 0.93 * a)
            hand(c, "走进世界", 447, 226, 84, (t - 0.82) / 1.17, 715, white, "c", a, "Bold")
            hand(c, "海滨    服务器实景", 450, 306, 48, (t - 1.32) / 0.98, 608, 0xFFA5F4EF, "c", a)
        return True
    engage = gate(t, -0.1, 0.71)
    end = gate(t, 5.05, 6.02)
    # Keypress cue is a guide to the captured action, not recorded input telemetry.
    if end < 1:
        haze(c, 432, 695, 546, 230, 0xFF07172C, 0.95 * engage)
        physical_key(
            c, 254, 686, 147, 147, "W", gate(t, 0.53, 0.85) * (1 - gate(t, 5.05, 5.53)), engage
        )
        hand(c, "向前走", 554, 700, 65, (t - 0.49) / 0.87, 389, white, "c", 1 - end)
    if end > 0:
        # Draw a top-down key cluster into the empty half of the frame.
        z = gate(t, 5.46, 10.18)
        haze(c, 441, 546, 775, 616, 0xFF0B253E, 0.90 * end)
        for n, (cap, xx, yy, word, when) in enumerate(
            [
                ("W", 414, 319, "前进", 0),
                ("S", 414, 483, "后退", 7.54),
                ("A", 245, 483, "左移", 8.47),
                ("D", 583, 483, "右移", 9.39),
            ]
        ):
            when0 = (
                gate(t, when - 0.14, when + 0.09) * (1 - gate(t, when + 0.61, when + 0.81))
                if n
                else 1 - gate(t, 6.99, 7.34)
            )
            physical_key(c, xx, yy, 143, 124, cap, when0, end)
            centered(c, word, xx, yy + (110 if n else -108), 38, white, "Medium", 155, end)
        physical_key(
            c,
            412,
            746,
            482,
            126,
            "Space",
            gate(t, 10.15, 10.45) * (1 - gate(t, 10.83, 11.19)),
            gate(t, 9.48, 10.08),
        )
        if t > 9.7:
            hand(c, "跳跃", 410, 874, 43, (t - 9.79) / 0.62, 314, white, "c")
        if t > 11.05:
            q = gate(t, 11.14, 11.85)
            haze(c, 1488, 273, 481, 237, 0xFF08243C, q)
            physical_key(
                c,
                1351,
                261,
                206,
                145,
                "Esc",
                gate(t, 12.23, 12.56) * (1 - gate(t, 13.05, 13.47)),
                q,
            )
            hand(c, "松开鼠标", 1643, 281, 52, (t - 11.62) / 0.68, 290, white, "c")
    return True


def ordinary(c, t, L, cut):
    study(c, t, 2)
    x = 865 + 63 * gate(t, 0.6, 5)
    prop(c, computer, x, 382, 2.19, t, out(t / 0.91))
    q = out((t - 0.76) / 0.65)
    box(c, x - 470, 154, 940, 373, 14, 0xFFEEF5FD, mid, 3.1, q)
    box(c, x - 448, 424, 896, 84, 8, 0xFF183456, None, 0, q)
    talk = "你好"
    status = gate(t, 5.15, 5.66)
    physical_key(
        c,
        263,
        711,
        151,
        121,
        "T",
        gate(t, 0.95, 1.3) * (1 - gate(t, 1.69, 2)),
        out((t - 0.72) / 0.47),
    )
    physical_key(
        c,
        1610,
        711,
        248,
        131,
        "Enter",
        gate(t, 4.81, 5.15) * (1 - gate(t, 5.49, 5.84)),
        out((t - 3.16) / 0.82),
    )
    colloq = "你好"[: round(gate(t, 2.57, 4.04) * 2)]
    if colloq:
        tx(c, colloq, x - 416, 484, 51, white, "Medium", "l", 545, 1 - status)
    if t < 4.7 and t > 0.88 and t % 0.83 < 0.47:
        xx = x - 408 + measure(colloq, 51, "Medium")
        line(c, (xx, 443), (xx, 486), white, 4)
    hand(c, "你好", x - 416, 359, 66, (t - 5.03) / 0.61, 738, teal)
    if status:
        small_word(c, "聊天示意", x + 271, 236, t - 5.11, 325, 1, 0, navy, 39)
    haze(c, 944, 845, 700, 89, white, 0.95)
    box(c, 500, 786, 881, 91, 35, alpha(white, 0.89))
    small_word(
        c,
        "按 Esc 取消未发出的文字",
        940,
        850,
        t - 2.67,
        1074,
        1 - gate(t, cut - 0.6, cut + 0.04),
        0,
        teal,
        46,
    )
    small_word(c, "普通消息可能会同步到群里", 948, 850, t - cut + 0.06, 1136, 1, 0, warm, 50)


def voice(c, i, t, L, cut):
    study(c, t, 1)
    full = i.index == 11
    title = out(t / 0.92)
    mic = out((t - 0.38) / 1.13)
    x = 589 - 112 * gate(t, 0.6, 5.08)
    y = 378
    box(c, x - 91, y - 183, 182, 318, 91, white, blue, 6, mic)
    for q0 in range(8):
        line(
            c,
            (x - 51, y - 98 + q0 * 22),
            (x + 51, y - 98 + q0 * 22),
            mid,
            4,
            gate(t, 0.63 + 0.05 * q0, 1.47 + 0.05 * q0),
        )
    curve(
        c, [(x - 145, y + 22), (x - 145, y + 268, x + 145, y + 268, x + 145, y + 22)], navy, 6, mic
    )
    line(c, (x, y + 206), (x, y + 290), navy, 7, mic)
    line(c, (x - 126, y + 290), (x + 126, y + 290), navy, 7, mic)
    mute = gate(t, cut + 0.19, cut + 1.09) * (1 - gate(t, cut + 2.39, cut + 3.13)) if full else 0
    if mute:
        line(c, (x - 193, y + 173), (x + 193, y - 193), white, 23, mute)
        line(c, (x - 193, y + 173), (x + 193, y - 193), warm, 8, mute)
    for j in range(26):
        xx = x + (j - 12.5) * 19
        s = 0.33 + 0.33 * math.cos(t * 2.59 - j * 0.72) + 0.19 * math.cos(3.71 * t - j * 0.34)
        length = 4 + 74 * max(0, s) * (1 - mute) * math.sin((j + 0.5) / 26 * pi)
        line(
            c,
            (xx, 789 - length),
            (xx, 789 + length),
            teal,
            6,
            gate(t, 0.86 + j * 0.016, 1.54 + j * 0.016),
        )
    if full:
        for j, (nm, cap, at) in enumerate(
            [
                ("F9", "语音设置", 0.76),
                ("F12", "切换静音", cut - 1.74),
                ("F1", "按住说话", cut + 1.25),
            ]
        ):
            y = 224 + j * 235
            z = t - at
            on = gate(z, 1, 1.26) * (
                1 - gate(z, 2.85 if j == 2 else 1.71, 3.05 if j == 2 else 2.06)
            )
            physical_key(c, 1032, y, 219, 140, nm, on, out(z / 0.8))
            hand(c, cap, 1243, y + 15, 57, (z - 0.36) / 0.83, 561, navy)
            if j == 2:
                hand(c, "仅限按键说话模式", 1243, y + 83, 40, (z - 0.55) / 0.82, 544, teal)
            if j == 0:
                hand(
                    c, "默认语音激活，留意周围谈话", 1243, y + 80, 38, (z - 0.88) / 0.82, 593, teal
                )
    else:
        for j, cap in enumerate(["系统麦克风", "应用访问权限", "游戏输入与输出", "检查是否静音"]):
            s = t - 0.72 - j * 2.65
            yy = 192 + 176 * j
            curve(
                c,
                [(x + 105, 286 + 55 * j), (861, 288 + 55 * j, 822, yy, 1010, yy)],
                teal,
                3.01,
                out(s / 1.14),
            )
            checkmark(c, 1011, yy, 26, out((s - 0.91) / 0.61), teal, 5)
            hand(c, cap, 1117, yy + 21, 55, (s - 0.51) / 0.78, 690, navy)


# MOVEMENT AND VOICE
def translation(c, pl, t, L, cut):
    study(c, t, 0)
    # Match the keycap entering from the right to the edge of the target frame.
    v = pl.vid("footage/painting.mp4")
    shot = v(round(min(2.94, max(0.16, t - 1.21)) * 60))
    amount = gate(t, 1.6, 4.9)
    wide = 1066 + 151 * amount
    px = 77
    py = 429 - wide * 0.28125
    h = wide * 0.5625
    box(c, px - 13, py - 13, wide + 26, h + 26, 16, white, navy, 3.1, out(t / 0.82))
    pic(c, shot, px, py, wide, h, gate(t, 0.35, 1.15))
    aim = gate(t, 3.1, 4)
    a = 1 - gate(t, cut - 1.01, cut + 0.21)
    cx = px + wide * 0.5
    cy = py + h * 0.5
    line(c, (cx - 15, cy), (cx + 15, cy), white, 4, aim)
    line(c, (cx, cy - 15), (cx, cy + 15), white, 4, aim)
    dot(c, cx, cy, 37, None, alpha(white, 0.84), 3, aim)
    label(c, (cx + 36, cy), (1017, 234), "对准画框", "八格以内", t - 3.29, 351, 47, 0, False, a)
    q = gate(t, 0.95, 1.83)
    press = gate(t, 4.35, 4.57) * (1 - gate(t, 5.13, 5.46))
    physical_key(c, 1594, 377, 226, 197, "F7", press, q)
    hand(c, "按一次", 1586, 634, 57, (t - 2.11) / 0.89, 419, navy, "c", a)
    hand(c, "等候译文", 1587, 699, 42, (t - 4.81) / 0.82, 436, teal, "c", a)
    hand(c, "移开准星", 1580, 623, 57, (t - cut + 0.09) / 0.8, 487, navy, "c")
    hand(c, "或再按一次收起", 1579, 701, 46, (t - cut - 0.34) / 0.78, 522, teal, "c")
    small_word(c, "画框原图    对准位置示意", 690, 839, t - 0.76, 1115, 1, 0, navy, 44)


def key_setting(c, i, t, L, cut):
    study(c, t, 1)
    x = 845 - 415 * gate(t, 0.41, 2.01)
    y = 402
    q = gate(t, 0.08, 0.72)
    hot = gate(t, 1.19, 1.45) * (1 - gate(t, 2.14, 2.51))
    physical_key(c, x, y, 389, 301, "F8", hot, q)
    small_word(c, "MineAstr 设置", x, 758, t - 0.84, 645, 1, 0, navy, 54)
    for n, word in enumerate(("显示游戏内译文", "显示告示牌/画框浮选译文")):
        tm = t - 2.36 - 1.32 * n
        yy = 302 + 216 * n
        curve(
            c,
            [(x + 193, y + 55 * n), (714, y + 55 * n, 733, yy, 873, yy)],
            teal,
            3.06,
            out(tm / 0.94),
        )
        dot(c, 873, yy, 12, white, teal, 4, out((tm - 0.67) / 0.43))
        hand(c, word, 944, yy + 21, 54, (tm - 0.61) / 0.85, 857, navy)
    small_word(
        c,
        "先检查这两个选项",
        1307,
        781,
        t - 4.05,
        961,
        1 - gate(t, cut - 0.4, cut + 0.17),
        0,
        teal,
        48,
    )
    small_word(c, "键位不同，去「按键绑定」确认", 1326, 784, t - cut + 0.19, 978, 1, 0, teal, 47)


def quittime(c, i, t, L, cut):
    study(c, t, 2)
    a = gate(t, cut, cut + 1.14)
    x = 855 - 387 * gate(t, 0.49, 3.49)
    if a < 1:
        physical_key(
            c,
            x,
            452,
            407,
            291,
            "Esc",
            gate(t, 1.13, 1.56) * (1 - gate(t, 2.15, 2.48)),
            out(t / 0.92) * (1 - a),
        )
        label(
            c,
            (x + 194, 431),
            (1282, 377),
            "先站到安全处",
            "多人游戏不会暂停",
            t - 2.43,
            721,
            63,
            0,
            False,
            1 - a,
        )
        small_word(c, "离开服务器时先点「断开连接」", 1132, 729, t - 4.61, 1291, 1 - a, 0, navy, 53)
    if a > 0:
        detail_desktop(
            c,
            "neo4",
            (4, 21),
            t - cut,
            "exit",
            (102, 233, 396, 208),
            "退出游戏",
            "等游戏窗口完全关闭",
            t - cut - 1.32,
            gate(t, cut + 1, cut + 1.56),
            0,
            True,
            a,
        )


# FUNCTION KEYS
def landscapes(pl, c, t, L, cut):
    i = pl.i
    k = pl.k
    study(c, t, 1)
    if k == (10, 0):
        lens = gate(t, 1.86, 4.92)
        cx = mix(960, 669, lens)
        cy = mix(540, 407, lens)
        w = mix(1920, 448 * 2.34, lens)
        h = w * 9 / 16
        prop(c, computer, cx, cy + 28 * (w / 448), w / 448, t, out((t - 1.65) / 1.26))
        r = pl.vid("footage/coast-53.mp4")
        pic(c, r(t * 60), cx - w / 2, cy - h / 2, w, h, 1)
        if lens > 0.66:
            small_word(c, "画面与地图", 1548, 380, t - 4.04, 590, 1, 0, navy, 68)
            small_word(c, "按需开启", 1549, 466, t - 4.31, 587, 1, 0, teal, 50)
            prop(c, maptiles, 1546, 186, 0.382, t, out((t - 3.92) / 0.81))
            q = gate(t, 4.96, 5.66)
            pic(c, "surround/neo4.png", cx - w / 2, cy - h / 2, w, h, q)
            s = w / 1920
            rect = menu_rect(
                "options", cx - w / 2 + 528 * s, cy - h / 2 + 262 * s, 864 * s, 514 * s
            )
            atom(c, *rect, t - 5.33, q, teal)
            guide_cursor(
                c,
                *pointer_move((810, 381), pin(rect, 0.85, 0.68), gate(t, 5.09, 6.92)),
                (t - 7.33) / 0.71,
                False,
                0.79,
                q,
            )
            v = gate(t, 5.01, 5.85)
            if v > 0:
                bx, by, bw = 1238, 564, 592
                src = (37, 307, 384, 102)
                z = bw / src[2]
                box(
                    c,
                    bx - 5,
                    by - 5,
                    bw + 10,
                    src[3] * z + 10,
                    9,
                    alpha(white, v),
                    alpha(mid, v),
                    3.1,
                )
                pic(c, "stills/shot-04-21.png", bx, by, bw, src[3] * z, v, src)
                r0 = menu_rect("options", bx - src[0] * z, by - src[1] * z, 864 * z, 514 * z)
                atom(c, *r0, t - 5.46, v, teal)
                small_word(c, "选项", 1530, 816, t - 5.14, 568, 1, 0, teal, 42)
    elif k == (10, 14):
        z = gate(t, 1.67, 4.16)
        x = 881 - 403 * z
        prop(c, maptiles, x, 443, 1.31 - 0.23 * z, t, out(t / 1.36))
        small_word(c, "走过的地方    本地地图", x, 803, t - 0.51, 816, 1, 0, navy, 56)
        if z:
            cx = 1426
            cy = 435
            w = 784
            box(
                c,
                cx - w / 2 - 10,
                cy - w * 0.282 - 10,
                w + 20,
                w * 0.564 + 20,
                20,
                white,
                navy,
                3,
                z,
            )
            u = gate(t, cut - 0.33, cut + 1.04)
            v = pl.vid("footage/coast-40.mp4")
            pic(c, v((t - 3.03) * 60), cx - w / 2, cy - w * 0.28125, w, w * 0.5625, z)
            small_word(c, "远景    较远的地形", cx, 808, t - 3.26, 756, 1 - u, 0, teal, 54)
            if u > 0:
                box(c, cx - w / 2, cy - w * 0.28125, w, w * 0.5625, 7, alpha(pale, u))
                realclip(c, "stills/shot-10-16.png", cx - w / 2, cy - w * 0.28125, w, w * 0.5625, u)
                small_word(c, "缺少区域可手动下载", cx, 807, t - cut + 0.08, 755, 1, 0, teal, 54)
            small_word(
                c,
                "两项功能可以分开用",
                977,
                125,
                t - 3.66,
                1105,
                1 - gate(t, cut - 0.3, cut + 0.87),
                0,
                navy,
                55,
            )
            small_word(
                c, "进服后下载    或    进服前预载", 954, 125, t - cut + 0.36, 1402, 1, 0, navy, 51
            )
    else:
        # Reporting recipe, not a fabricated on/off comparison.
        q = gate(t, cut - 1.03, cut + 0.78)
        x = 663 - 197 * gate(t, 0.48, 3.41)
        prop(c, maptiles, x, 433, 1.12, t, out(t / 0.98) * (1 - q))
        for j, cap in enumerate(["下载范围与图层", "是否停过同步", "时间和所选线路"]):
            at = t - 1.04 - j * 1.04
            label(
                c,
                (x + 242, 338 + 106 * j),
                (1328, 239 + 217 * j),
                cap,
                "",
                at,
                726,
                56,
                0,
                False,
                1 - q,
                None,
                False,
            )
        small_word(c, "具体坐标只私发管理员", 526, 802, t - 2.48, 862, 1 - q, 0, teal, 50)
        if q:
            scene = pl.vid("footage/coast-116.mp4")
            shot = scene(65)
            box(c, 239, 100, 965, 556, 12, white, navy, 3, q)
            pic(c, shot, 249, 110, 945, 535, q)
            form(c, [(270, 274), (270, 131), (411, 131)], None, white, 4, q)
            line(c, (1022, 623), (1173, 623), white, 4, q)
            line(c, (1173, 623), (1173, 472), white, 4, q)
            hand(c, "同一位置", 1484, 270, 61, (t - cut) / 0.86, 542, navy, "c")
            hand(c, "同一方向", 1484, 385, 61, (t - cut - 0.47) / 0.86, 542, navy, "c")
            hand(c, "每次只改一项", 1478, 547, 50, (t - cut - 0.92) / 0.86, 629, teal, "c")
            small_word(c, "拍下改动前后的两张图", 792, 803, t - cut - 0.8, 1041, 1, 0, navy, 54)
    return False


# LANDSCAPES
def backup_lens(c, x, y, k, t, mode, alpha0):
    # One native screen in the display and its uncropped title/button area in a magnifier.
    # No labels over the desktop. Every outline uses the source window's actual offset.
    if alpha0 < 0.001:
        return
    left = x - k * 224
    top = y - k * 154
    s = k * 448 / 1920
    ox = left + 528 * s
    oy = top + 262 * s
    text = {
        "version": ("核对当前版本", "游戏窗口左下角"),
        "exit": ("正常退出", "等游戏窗口完全关闭"),
        "start": ("同一实例", "确认版本后，再启动"),
        "arrived": ("等到主菜单", "确认下载已经结束"),
    }[mode]
    file = "stills/shot-04-11.png" if mode == "start" else "stills/shot-04-21.png"
    roi = (
        (0, 348, 336, 166)
        if mode == "version"
        else (0, 328, 330, 186)
        if mode == "start"
        else (79, 197, 433, 203)
    )
    box0 = (
        (lambda *args: menu_rect("exit", *args))
        if mode == "exit"
        else (lambda *args: anchored((4, 11), 0, *args))
        if mode == "start"
        else (lambda *args: anchored((4, 21), 0, *args))
    )
    rr = box0(ox, oy, 864 * s, 514 * s)
    w = 692
    z = w / roi[2]
    h = roi[3] * z
    bx = 1112
    by = 434 - h / 2
    if mode == "arrived":
        rr = (ox, oy, 864 * s, 514 * s)
        roi = (0, 0, 864, 514)
        z = w / roi[2]
        h = roi[3] * z
        by = 435 - h / 2
    # Origin sits on the bezel. The line never covers another button.
    box(c, bx - 4, by - 4, w + 8, h + 8, 9, alpha(white, alpha0), alpha(mid, alpha0), 3.4)
    pic(c, file, bx, by, w, h, alpha0, roi)
    hand(c, text[0], bx + w / 2, 149, 58, t / 0.76, w, navy, "c", alpha0, "Bold")
    hand(c, text[1], bx + w / 2, 758, 43, (t - 0.35) / 0.73, w, teal, "c", alpha0)
    box(c, *rr, min(4, rr[3] * 0.15), None, alpha(white, alpha0), 4.6, out(t / 0.39))
    box(c, *rr, min(4, rr[3] * 0.15), None, alpha(teal, alpha0), 2.6, out(t / 0.41))
    start = pin(rr, 1, 0.5)
    ctx = pin((bx, by, w, h), 0, 0.5)
    leg(
        c,
        [
            (x + 235 * k + 14, start[1]),
            (x + 235 * k + 49, start[1], bx - 59, ctx[1], bx - 9, ctx[1]),
        ],
        t,
        0.69,
        alpha(teal, alpha0),
        4.2,
        0.15,
        0.93,
    )
    if mode != "arrived":
        r = box0(bx - roi[0] * z, by - roi[1] * z, 864 * z, 514 * z)
        atom(c, *r, t - 0.19, alpha0, teal)
        if mode == "exit":
            guide_cursor(
                c,
                *pointer_move((bx + w - 32, by + h - 38), pin(r, 0.88, 0.7), gate(t, 0.23, 1.5)),
                (t - 1.57) / 0.6,
                False,
                0.88,
                alpha0 * gate(t, 0.16, 0.57),
            )


def backup_steps(pl, c, t, L, cut):
    study(c, t, 2)
    i = pl.i
    k = pl.k
    if i.index == 6:
        study(c, t, 1)
        # Edges rather than a rolling version counter. New installs do not make the trip.
        ways = [
            [
                (266, 506),
                (510, 506),
                (542, 440, 583, 411, 617, 398),
                (706, 336, 820, 322, 968, 322),
                (1464, 322),
            ],
            [(275, 720), (593, 720, 719, 327, 895, 322)],
            [(1046, 731), (1274, 737, 1445, 488, 1471, 341)],
        ]
        names = [
            ("RC3 至 RC4C", 267, 437, 0.58),
            ("或 3.4.0", 273, 587, 1.03),
            ("3.4.1", 599, 290, 2.29),
            ("较新的实例", 340, 802, 3.45),
            ("3.4.4", 973, 253, 4.08),
            ("3.5.0", 1500, 222, 6.04),
        ]
        for j, line0 in enumerate(ways[:2]):
            rise = out((t - 0.92 - j * 2.91) / (5.94 - j * 3.55))
            curve(c, line0, blue if not j else teal, 4.33, rise)
            if rise > 0:
                dot(c, *getpath(line0, rise), 14, white, teal, 4)
        for nm, x, y, at in names:
            hand(
                c,
                nm,
                x,
                y,
                67 if x > 1420 else 52,
                (t - at) / 0.72,
                493,
                ink if x < 1420 else teal,
                "c",
                1,
                "Bold" if x > 1420 else "Medium",
            )
        for j, (x, y, dt) in enumerate(
            [
                (266, 506, 0.8),
                (617, 398, 1.99),
                (968, 322, 3.16),
                (1461, 322, 5.36),
                (275, 720, 3.64),
            ]
        ):
            dot(c, x, y, 13, white, teal, 4, gate(t, dt, dt + 0.51))
        # Final destination is verified against the real in-game version, not the folder.
        vis = gate(t, cut - 0.7, cut + 0.81)
        if vis:
            img = loadpic("stills/shot-01-04.png")
            xx = 1079
            yy = 515
            ww = 644
            pic(c, img, xx, yy, ww, ww * 103 / 276, vis, (1, 166, 276, 103))
            rr = anchored((1, 4), 0, xx, yy, ww, ww * 103 / 276, (1, 166, 276, 103))
            atom(c, *rr, t - cut + 0.11, vis, teal)
            leg(
                c,
                [(1467, 325), (1494, 417, 1380, 432, *pin(rr, 0.7, 0))],
                t,
                1.53,
                teal,
                4,
                cut - 0.31,
                0.85,
            )
            small_word(c, "在主菜单核对", 1431, 855, t - cut + 0.17, 687, 1, 0, teal, 46)
        small_word(c, "可能经过", 544, 178, t - 1.38, 423, 1 - vis, 0, teal, 44)
        small_word(c, "每次都等正常退出后，再启动", 499, 151, t - cut + 0.17, 894, 1, 0, teal, 46)
        return
    if i.index == 1:
        x = 805 - 273 * gate(t, 0.06, 1.46)
        y = 450
        q = gate(t, cut - 2.86, cut - 0.48)
        z = gate(t, cut - 0.54, cut + 2.67)
        prop(c, computer, x, y, 1.99, t, out(t / 0.95))
        pc_baseline(c, x, y, 1.99, "neo4", gate(t, 0.39, 1.11) * (1 - q))
        backup_lens(
            c, x, y, 1.99, t - 1.16, "version", gate(t, 1.21, 1.64) * (1 - gate(t, 3.42, 3.83))
        )
        backup_lens(c, x, y, 1.99, t - 3.82, "exit", gate(t, 3.83, 4.17) * (1 - q))
        if q:
            prop(c, folder, x, y - 45, 0.84, t, q, "游戏目录", "", False)
            prop(c, folder, 1423, 440, 1.23, t, z, "另一处备份", "", False, angle=3.4)
            for j, word in enumerate(["地图", "设置", "存档"]):
                u = gate(t, cut - 0.29 + 0.53 * j, cut + 3.24 + 0.63 * j)
                if u:
                    prop(
                        c,
                        page,
                        mix(x, 1250 + 173 * j, u),
                        395 - 134 * sin(u * pi) - 166 * u,
                        0.52,
                        t,
                        out(u * 7),
                        word,
                        False,
                        angle=j * 4 - 4,
                    )
            small_word(c, "检查文件是否齐全", 1423, 862, t - cut - 2.09, 812, 1, 0, teal, 54)
            small_word(c, "保留原件", 534, 862, t - cut + 0.01, 533, 1, 0, navy, 51)
        return
    # Open → get to menu → exit normally → open the SAME installation.
    x = 539
    y = 449
    k = 2.00
    prop(c, computer, x, y, k, t, out(t / 0.86))
    enter = gate(t, 1.44, 2.74)
    go = gate(t, cut - 2.59, cut - 0.93)
    again = gate(t, cut + 2.12, cut + 3.82)
    p = enter - go + again
    pc_baseline(c, x, y, k, "testing", gate(t, 0.39, 1.21))
    pc_baseline(c, x, y, k, "neo4", p)
    for label0, first, last in (
        ("arrived", 1.95, 4.44),
        ("exit", 4.44, 7.41),
        ("start", 7.41, cut + 2.63),
        ("arrived", cut + 2.63, L),
    ):
        a = gate(t, first, first + 0.39) * (1 - gate(t, last - 0.39, last))
        if a > 0:
            backup_lens(c, x, y, k, t - first, label0, a)
    if t > cut:
        small_word(c, "这次启动可能只确认上次更新", 930, 850, t - cut + 0.23, 1377, 1, 0, teal, 45)
    else:
        small_word(c, "不要强行结束游戏", 966, 850, t - 1.03, 1017, 1 - go, 0, navy, 47)


def put_jar(c, i, t, L, cut):
    study(c, t, 0)
    prop(c, folder, 1416, 499, 1.47, t, gate(t, 0.71, 2.42), "mods", "", False, angle=3)
    a = gate(t, cut + 0.24, cut + 3.19)
    prop(
        c,
        page,
        454 + 891 * a,
        407 - 136 * a - 139 * sin(a * pi),
        1.35 - 0.67 * a,
        t,
        out(t / 0.83),
        "JAR",
        False,
        angle=5 - 8 * a,
    )
    small_word(c, "作者提供的原文件", 452, 758, t - 0.64, 779, 1 - a, 0, navy, 55)
    small_word(c, "当前实例的文件夹", 1417, 812, t - 1.31, 768, 1, 0, navy, 52)
    label(
        c,
        (1158, 510),
        (767, 202),
        "确认确实缺少",
        "先退出游戏",
        t - 2.51,
        692,
        61,
        0,
        False,
        1 - gate(t, cut - 1.03, cut + 0.18),
    )
    if t >= cut:
        small_word(c, "同名或不同版本已存在", 537, 410, t - cut + 0.02, 895, a, 0, ink, 59)
        small_word(c, "先停下，请管理员核对", 531, 535, t - cut + 0.39, 749, a, 0, warm, 53)


# UPDATE FLOW
def where_failed(pl, c, t, cut, L):
    i = pl.i
    study(c, t, 1)
    if i.index == 0:
        xs = (285, 718, 1173, 1631)
        curve(
            c,
            [
                (-35, 496),
                (83, 470, 186, 515, 285, 522),
                (418, 543, 569, 547, 718, 505),
                (890, 456, 1026, 418, 1173, 427),
                (1325, 439, 1505, 497, 1631, 511),
                (1759, 529, 1877, 519, 1981, 502),
            ],
            teal,
            4,
            out((t - 0.21) / 5.18),
        )
        for j, (x, nm, y, idx) in enumerate(
            zip(xs, i.params, (522, 505, 427, 511), (1, 3, 12, 19))
        ):
            z = t - 0.38 - j * 0.91
            q = out(z / 0.91)
            if z <= 0:
                continue
            look = [page, folder, computer, rack][j]
            cap = [("ZIP", True), ("安装",), (), ()][j]
            prop(c, look, x, y - 222, (0.83, 0.61, 0.60, 0.63)[j], z, q, *cap)
            dot(c, x, y, 12, white, navy, 4, out((z - 0.38) / 0.59))
            hand(c, nm, x, y + 106, 53, (z - 0.42) / 0.87, 406, ink, "c")
            hand(c, pl.when(idx), x, y + 182, 54, (z - 0.81) / 0.87, 386, teal, "c")
        small_word(c, "从出问题的地方看起", 966, 868, t - 2.19, 1159, 1, 0, navy, 46)
    elif i.index == 5:
        h1 = "HMCL 设置" if t < 4.62 else "设置 → 下载 → 下载源"
        h2 = "打开左下角的设置" if t < cut else "先记下原值，试完可改回"
        detail_desktop(
            c,
            "hmclhome",
            (5, 4),
            t,
            "hm",
            (0, 272, 345, 202),
            h1,
            h2,
            t - 0.92,
            gate(t, 0.86, 1.24),
            0,
            True,
        )
    elif i.index == 19:
        z = gate(t, 0.53, 3.42)
        x = 740 - 307 * z
        prop(c, computer, x, 469, 1.15, t, out(t / 1.15), "断开提示", 0)
        for j, (what, how) in enumerate(
            (
                ("连接超时", "换一条线路"),
                ("绑定指令", "回到 " + pl.marks[8]),
                ("登录失败", "核对玩家名和密码"),
                ("版本不匹配或解码错误", "保留断线画面和日志"),
            )
        ):
            tm = t - (0.94, 3.31, 5.44, cut + 0.19)[j]
            py = 154 + 196 * j
            col = teal if j < 3 else warm
            curve(
                c,
                [(x + 268, 362 + 59 * j), (855, 356 + 59 * j, 858, py, 999, py)],
                col,
                3.2,
                out(tm / 0.90),
            )
            dot(c, 999, py, 9, white, col, 3.2, out((tm - 0.54) / 0.67))
            hand(c, what, 1077, py - 6, 50, (tm - 0.46) / 0.94, 731, ink)
            hand(c, how, 1077, py + 60, 48, (tm - 0.94) / 0.76, 697, col)
        small_word(c, "先看提示里写了什么", x, 795, t - 0.88, 696, 1, 0, navy, 48)


def find_zip(c, i, t, L, cut):
    study(c, t, 2)
    # Complete and partial downloads live in the browser, distinct from shortcuts on the desktop.
    prop(c, page, 475, 461, 1.54, t, out(t / 1.04), "ZIP", True, angle=2.7 * gate(t, 0, 5) - 2.4)
    for j, cap in enumerate(["文件名以 .zip 结尾", "对照官网标出的大小", "看看保存在哪个文件夹"]):
        x = 1057
        y = 249 + 190 * j
        z = t - 1.21 - j * 1.32
        curve(
            c, [(666, 414 + j * 35), (816, 420 + j * 35, 849, y, 981, y)], teal, 3.2, out(z / 1.06)
        )
        hand(c, cap, x, y + 12, 56, (z - 0.69) / 0.85, 838, navy)
    q = gate(t, cut - 0.65, cut + 0.21)
    small_word(c, "先看浏览器下载记录", 972, 835, t - 0.97, 1568, 1 - q, 0, teal, 50)
    small_word(c, "提示已阻止，先看安全记录", 977, 834, t - cut + 0.18, 1430, 1, 0, warm, 54)


# TROUBLESHOOTING
def log_draw(c, i, t, cut, L, x, z):
    n = i.index
    hand(c, "TXT" if n == 5 else "LOG", x - 49, 346, 73, (t - 0.66) / 0.75, 212, navy, "c")
    if n == 0:
        # A crash leaves a last trace on the log. The paper carries that trace into the next view.
        label(
            c,
            (x + 176, 412),
            (1301, 382),
            "先留下这次记录",
            "再重新打开游戏",
            t - 1.09,
            781,
            71,
            -1,
        )
        leg(
            c,
            [(x - 148, 508), (757, 534, 701, 677, 1034, 659), (1309, 701, 1528, 526, 1986, 757)],
            t,
            2.28,
            teal,
            4,
            2.95,
            1.02,
        )
        small_word(c, "反馈与诊断", x, 842, t - 2.18, 639, 1, 0, navy, 49)
    elif n == 2:
        prop(
            c, folder, 1422, 465, 1.39, t, gate(t, 0.83, 2.71), "日期和时间", "", False, angle=1.62
        )
        a = gate(t, cut - 0.81, cut + 2.65)
        prop(
            c,
            page,
            x + (1412 - x) * a,
            370 - 83 * a - 184 * sin(a * pi),
            0.71,
            t,
            gate(a, 0, 0.18),
            "LOG",
            False,
            angle=3 * a,
        )
        leg(c, [(642, 398), (883, 247, 1114, 181, 1405, 276)], t, 1.41, teal, 5, cut - 1.09, 1.97)
        small_word(c, "出错那次的日志", 459, 848, t - 0.62, 689, 1, 0, navy, 54)
        small_word(c, "复制到新文件夹", 1406, 845, t - 1.55, 751, 1, 0, teal, 54)
    elif n == 5:
        label(c, (x + 175, 478), (1378, 279), "启动器目录", "找到 PCL 文件夹", t - 0.89, 706, 60)
        prop(c, folder, 1358, 602, 0.85, t, gate(t, 2.36, 3.83), "PCL", "", False)
        arrow(c, 1113, 588, 753, 526, teal, 4, out((t - 4.19) / 1.12))
        hand(c, "Log1.txt", x + 24, 849, 67, (t - 2.31) / 0.86, 514, navy, "c")
        small_word(c, "数字 1", 852, 794, t - cut + 0.26, 247, 1, 0, teal, 48)
    elif n == 10:
        hand(c, "hs_err_pid", 840, 394, 68, (t - 0.84) / 0.97, 398, ink)
        dx = 840 + measure("hs_err_pid", 68, "Medium")
        hand(c, "1234", dx, 394, 68, (t - 1.44) / 0.68, 198, teal)
        hand(c, ".log", dx + measure("1234", 68, "Medium"), 394, 68, (t - 2) / 0.74, 220, ink)
        label(
            c,
            (dx + 78, 416),
            (1362, 661),
            "示例数字",
            "每次可能不同",
            t - 2.72,
            641,
            57,
            0,
            False,
            1,
            None,
            False,
        )
        small_word(c, "也可能是日志指定的其他路径", 1010, 858, t - cut + 0.31, 1332, 1, 0, navy, 45)
        small_word(c, "与 mods 文件夹同级", 1207, 194, t - 1.23, 885, 1, 0, navy, 54)
    elif n == 11:
        # Deliberately a placeholder, not somebody's profile path.
        hand(
            c,
            "An error report file … is saved as",
            1272,
            293,
            55,
            (t - 0.62) / 1.35,
            1147,
            ink,
            "c",
        )
        line(c, (878, 321), (1372, 321), teal, 4, out((t - 1.35) / 1.13))
        arrow(c, 842, 369, 842, 475, teal, 5, out((t - 2.01) / 0.91))
        hand(c, "下一行看保存位置", 1306, 507, 62, (t - 2.54) / 0.93, 865, teal, "c")
        hand(c, "… / hs_err_pid1234.log", 1301, 614, 56, (t - 3.04) / 1.1, 793, navy, "c")
        small_word(c, "电脑按 Ctrl + F 搜索", 1053, 834, t - 0.75, 1476, 1 - z, 0, navy, 53)
        small_word(
            c, "安卓从启动器进「版本文件夹」", 994, 834, t - cut + 0.21, 1419, 1, 0, navy, 52
        )


def notes_for_help(pl, c, t, cut, L):
    i = pl.i
    n = i.index
    study(c, t, 3)
    if n == 1 or n == 23:
        # Live letterpress on one open notebook. De-identified worked example.
        examples = ["电脑    Windows 10", "PCL2 启动 3.5.0", "今天 21:40", "加载到一半退出"]
        if n == 23:
            examples = [
                "Windows 10    PCL2    3.5.0",
                "21:40    加载一半时退出",
                "已重试过一次",
                "仍然进不了主菜单",
            ]
        headings = (
            ["哪台设备", "进行到哪一步", "具体时间", "发生了什么"]
            if n == 1
            else ["环境示例", "问题", "尝试过", "结果"]
        )
        q = out(t / 0.98)
        tiltbook(c, 939, 487, 1516, 674, q)
        for j, (a, b) in enumerate(zip(headings, examples)):
            y = 298 + j * 123
            tr = t - 1.01 - (j * 1.42 if j < 2 else cut + (j - 2) * 1.48 - 1.77)
            if tr < 0:
                continue
            hand(c, a, 528, y, 50, tr / 0.72, 517, teal, "c")
            line(c, (724, y + 21), (870, y + 21), teal, 2.31, out((tr - 0.22) / 0.71))
            hand(c, b, 1316, y, 51, (tr - 0.39) / 0.88, 648, ink, "c")
        hand(
            c,
            "给管理员的留言" if n == 23 else "先记下这几件事",
            965,
            96,
            55,
            (t - 0.34) / 0.82,
            1287,
            navy,
            "c",
        )
    elif n == 12:
        x = 531
        prop(c, folder, x, 484, 1.58, t, out(t / 1.07), ".motiquies-update", "", False, angle=-2)
        for j, tag in enumerate(["状态", "LOG", "TSV"]):
            prop(
                c,
                page,
                x + 169 * j - 169,
                298 - (j % 2) * 30,
                0.76,
                t,
                gate(t, 1.14 + j * 0.37, 2.05 + j * 0.37),
                tag,
                False,
                angle=j * 6 - 6,
            )
        for j, (a, b) in enumerate(
            [("拍清当前版本和开关", "保留完整报错"), ("events.log", "journal.tsv")]
        ):
            y = 308 + 361 * j
            label(c, (x + 294, 402 + j * 85), (1409, y), a, b, t - 1.41 - j * (cut - 1.64), 747, 57)
        small_word(c, "开头有一个点", 551, 839, t - 2.78, 720, 1, 0, teal, 51)
    elif n == 16:
        # Diagram of duration, explicitly not a live reading.
        axis = 1432
        hand(c, "一次联合记录的时间示意", 947, 212, 65, (t - 0.47) / 0.91, 1451, navy, "c")
        leg(c, [(150, 489), (1720, 489)], t, 2.14, sky, 6, 0.25, 0.58)
        line(c, (232, 488), (1664, 488), blue, 4, out((t - 0.38) / 3.16))
        for j, (at, s1, s2) in enumerate(
            [
                (0, "启动", ""),
                (3, "预热约 3 秒", ""),
                (63, "最多采集 60 秒", ""),
                (75, "", "约 75 秒看报告"),
            ]
        ):
            x = 232 + axis * at / 75
            y = [615, 352, 355, 619][j]
            v = t - 1.14 - j * 0.93
            dot(c, x, 488, 12, white, teal, 3.6, out(v / 0.79))
            line(c, (x, 488), (x, y + (34 if y < 488 else -72)), teal, 3, out(v / 0.78))
            hand(c, s1 + s2, max(322, min(1518, x)), y, 49, v - 0.36, 657, navy, "c")
        u = smooth((t - 1.14) / (L - 3.04))
        dot(c, 232 + axis * u, 488, 16, teal, white, 4)
        small_word(
            c,
            "走动，转身，切换手持物",
            936,
            827,
            t - 2.31,
            1429,
            1 - gate(t, cut - 0.51, cut + 0.15),
            0,
            navy,
            51,
        )
        small_word(
            c, "保持游戏在前台，等到报告保存提示", 946, 825, t - cut + 0.28, 1536, 1, 0, navy, 53
        )
    elif n == 17:
        prop(
            c, folder, 516, 486, 1.44, t, out(t / 0.91), "motiquies-bench", "ZIP", True, angle=-2.25
        )
        small_word(c, "找同一时间的报告", 521, 839, t - 0.85, 765, 1, 0, navy, 49)
        z = gate(t, cut - 0.79, cut + 1.04)
        if z < 1:
            label(
                c,
                (804, 471),
                (1379, 394),
                "联合报告 ZIP",
                "检查隐私后私发",
                t - 0.88,
                785,
                62,
                0,
                False,
                1 - z,
            )
        if z:
            for j, nm in enumerate(["TXT", "CSV", ".sparkprofile"]):
                x = 1110 + 264 * j
                prop(
                    c,
                    page,
                    x,
                    393 + (j % 2) * 58,
                    0.85,
                    t,
                    out((t - cut + 0.64 - j * 0.34) / 1.11),
                    nm,
                    False,
                    angle=-3 + 3 * j,
                )
            small_word(c, "没有 ZIP 时收集这些文件", 1370, 727, t - cut + 0.06, 927, 1, 0, teal, 51)
            small_word(
                c, "采样文件在 config / spark", 1372, 814, t - cut - 0.34, 894, 1, 0, navy, 47
            )


# LOGS AND REPORTS
@lru_cache(1)
def landing_paper():
    b, s, c = surface()
    c.clear(white)
    c.drawRect(R(0, 0, W, H), grad(0, 1080, 1408, 205, 0xFFE3F2F8, 0xFFF9FBFE, white))
    etched = trace_image(still("art/return.mp4", 263), True)
    pic(c, etched, 0, 0, W, H, 0.57)
    haze(c, 966, 493, 1317, 736, white, 1)
    haze(c, 964, 551, 1057, 511, white, 1)
    return s.makeImageSnapshot()


def last_land(pl, c, fr):
    t = fr / 60
    L = pl.i.frames / 60
    finish = gate(t, 7.46, 9.52)
    if t < 9.55:
        v = pl.vid("art/return.mp4")
        pic(c, v(min(t * v.fps, 263)), 0, 0, W, H)
    if t > 7.45:
        pic(c, landing_paper(), 0, 0, W, H, finish)
    # The path returns as ink. It becomes the underline that introduces the server address.
    p = [(-21, 1053), (379, 913, 492, 661, 803, 702), (1231, 757, 1630, 591, 2000, 420)]
    leg(c, p, t, 2.26, alpha(white, 0.94), 5, 6.83, 1.11)
    leg(c, p, t, 2.44, alpha(teal, 0.77), 3.4, 7.23, 1.32)
    note = gate(t, 8.41, 9.14) * (1 - gate(t, 11.03, 11.70))
    if note:
        haze(c, 960, 287, 691, 155, white, note)
        hand(c, "欢迎来到动静交映", 960, 314, 77, (t - 8.47) / 0.97, 1264, navy, "c", note)
    if t > 9.11:
        rise = gate(t, 10.85, 12.45)
        mark(c, 398, 399 - 94 * rise, 1124, t - 9.11, gate(t, 9.12, 9.41), 2.11)
        line(c, (674, 648), (1246, 648), hydro, 3, out((t - 10.85) / 1.21))
        hand(
            c, "motiquies.yuchan.moe", 961, 804, 81, (t - 11.56) / 1.11, 1446, ink, "c", 1, "Medium"
        )
    return True


def extras(pl, c, t, L, cut):
    if pl.i.ch == 13 and pl.i.index in (1, 12, 16, 17, 23):
        notes_for_help(pl, c, t, cut, L)
        return False
    raise ValueError((pl.k, pl.i.art))


# END RETURN
