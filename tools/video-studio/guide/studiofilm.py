"""Original hand drawn prop animation. Camera stays with the object being explained."""

from live import *
from studio import folder, shield, padlock, page, mouse, computer, mobile
from plates import maptiles, processor, blocks
from functools import lru_cache
from cut import F


def prop(c, fn, x, y, scale, t, v, *items, angle=0):
    if v <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    if angle:
        c.rotate(angle)
    fn(c, t, min(v, 1), *items)
    c.restore()


def leg(c, pts, t, d=1, color=teal, w=4, delay=0, linger=0.8):
    if t <= delay:
        return
    q = out((t - delay) / d)
    u = gate(t, delay + linger, delay + linger + d)
    if u < q:
        curve(c, pts, color, w, q, u)


def swing(t):
    return (1 - math.cos(math.pi * sat(t))) * 0.5


def smooth(t):
    return herm(sat(t))


@lru_cache(4)
def tabletop(kind=0):
    b, s, c = surface()
    studio_sky(c)
    if kind == 1:
        c.clear(white)
        c.save()
        c.translate(-164, 380)
        c.scale(1.51, 1.1)
        inkline(c, 4.3)
        c.restore()
    elif kind == 2:
        pic(c, deskbg(), -150, -90, 2220, 1260)
    elif kind == 3:
        c.clear(white)
        c.drawRect(R(0, 0, 1920, 1080), grad(0, 0, 0, 1080, white, 0xFFDFEDFB))
        c.save()
        c.translate(-72, 0)
        c.rotate(-5)
        for z in range(14):
            line(c, (0, 12 + z * 98), (2280, 12 + z * 98), 0xFFA9C7DD, 1.8)
        for k in range(15):
            line(c, (162 * k, -12), (137 + 162 * k, 1400), 0xFFA9C7DD, 1.6)
        c.restore()
    else:
        brushpot(c)
    c.drawColor(alpha(white, [0.25, 0.92, 0.71, 0.87][kind]))
    return s.makeImageSnapshot()


def study(c, t, kind=0):
    pic(c, tabletop(kind), 0, 0, 1920, 1080)
    # Slight ink shadows move with the pen, leaving the reading area quiet.
    if 0 < t < 3.15:
        for j in range(3):
            leg(
                c,
                [
                    (-80, 416 + j * 24),
                    (528, 342 + j * 23, 553, 806, 1154, 733 + j * 6),
                    (1747, 680, 1731, 552, 1966, 522 + j * 12),
                ],
                t,
                1.96,
                alpha(0xFF4D98BC, 0.19 - j * 0.032),
                1.3 + j * 1.52,
                j * 0.12,
                0.7,
            )


def small_word(c, txt, x, y, t, maxw=710, op=1, angle=0, tone=teal, sz=49):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    hand(c, txt, 0, 0, sz, t / 0.88, maxw, tone, "c", op)
    c.restore()


def of(c, img, x, y, w, h, q=1):
    a = loadpic(img) if isinstance(img, str) else img
    scale = max(w / a.width(), h / a.height())
    rw = w / scale
    rh = h / scale
    pic(c, a, x, y, w, h, q, ((a.width() - rw) / 2, (a.height() - rh) / 2, rw, rh))


@lru_cache(1)
def desk_in():
    b, s, c = surface()
    c.clear(white)
    pullout(c, 3.25)
    return s.makeImageSnapshot()


def deskline(c, t, times, video):
    pic(c, desk_in(), 0, 0, W, H)
    if t < 0.67:
        pullout(c, 2.6 + t)
    fade = gate(t, 0.0, 1)
    if fade <= 0:
        return
    target = video(round(max(0, t - 0.4) * 60))
    q = herm((t - 1.06) / 1.65)

    def show(z):
        if q > 0:
            pic(z, "surround/neo4.png", 0, 0, W, H)
        # The same bay contracts into the native window. No horizontal stretching.
        w = mix(W, 854, q)
        h = w * 480 / 854
        of(z, target, (W - w) * 0.5, mix(0, 293, q), w, h, fade)

    pcglass(c, show)
    phone_glass(c, lambda z: of(z, target, 0, 0, 500, 1080, fade))
    if t > 1.58:
        hand(c, "Windows", 179, 230, 48, (t - 1.67) / 0.94, 260, ink, "c", 1, "Bold")
        hand(c, "电脑", 176, 292, 44, (t - 1.89) / 0.94, 251, teal, "c")
        curve(c, [(189, 323), (204, 368, 260, 356, 327, 375)], teal, 4, gate(t, 1.78, 2.82))
    if t > 1.75:
        q1 = gate(t, 2.09, 3.36)
        curve(c, [(1567, 432), (1565, 394, 1600, 368, 1600, 305)], teal, 4, q1)
        dot(c, 1567, 432, 6.8, teal, white, 1, q1)
        hand(c, "Android", 1600, 201, 64, (t - 2.46) / 0.95, 462, ink, "c", 1, "Bold")
        hand(c, "安卓手机", 1600, 278, 48, (t - 2.73) / 0.96, 463, teal, "c")
    if t < 4.7:
        leg(
            c,
            [(1350, 271), (1410, 248, 1458, 301, 1478, 374), (1493, 401, 1482, 436, 1504, 457)],
            t,
            1.22,
            0xFF37BBBD,
            5.5,
            1.0,
            0.59,
        )


@lru_cache(1)
def deskstill():
    b, s, c = surface()
    c.clear(white)
    v = Rush("footage/coast-13.mp4")
    v.tutorial_still = True
    deskline(c, 6.24, [], v)
    v.close()
    return s.makeImageSnapshot()


def pausebar(c, t, marks):
    # The player controls are demonstrated as an action, not a list of stages.
    pic(c, deskstill(), 0, 0, W, H)
    u = gate(t, 0.13, 2.4)
    stop = gate(t, 4, 5.86)
    if t < 5.86:
        # Demonstrate the player in full screen, with its controls safely inside the bezel.
        q = herm(t / 1.06)

        def player(z):
            if not q:
                return
            z.save()
            z.clipRect(R(0, 0, W, H))
            z.drawColor(alpha(0xFF072142, 0.48 * q))
            box(z, 35, 831, 1850, 202, 20, alpha(0xFF06263E, 0.93 * q))
            line(z, (262, 938), (1813, 938), alpha(0xFFB2D2E6, q), 9)
            line(z, (262, 938), (701, 938), alpha(mint, q), 12, min(1, t / 2))
            dot(z, 262 + 439 * min(1, t / 2), 938, 17, alpha(white, q))
            if t < 2 or t > 4.17:
                for x in (102, 152):
                    box(z, x, 892, 17, 96, 3, alpha(white, q))
            else:
                form(z, [(102, 889), (102, 989), (177, 939)], white, None)
            pos = pointer_move((1273, 724), (132, 942), gate(t, 0.52, 1.95))
            guide_cursor(
                z,
                *pos,
                (t - (1.97 if t < 3.51 else 4.16)) / 0.61,
                False,
                1.77,
                gate(t, 0.51, 0.93) * (1 - gate(t, 4.66, 5.31)),
            )
            # The label sits over an even wash, entirely clear of the time ruler.
            box(z, 0, 0, 1920, 827, 0, alpha(0xFF06263E, 0.45 * q))
            hand(z, "随时暂停", 960, 360, 132, (t - 0.53) / 0.82, 1490, white, "c", q, "Bold")
            hand(z, "跟着自己的速度来", 960, 530, 88, (t - 0.93) / 0.86, 1540, 0xFFC7FFFA, "c", q)
            z.restore()

        pcglass(c, player)
    if t >= 4:
        # From the time ruler to three stops on the same transit drawing.
        pen = out((t - 4.03) / 2.21)
        curve(
            c, [(760, 552), (1012, 534, 1538, 518, 2140, 646)], alpha(0xFF3BAED0, 1 - stop), 6, pen
        )
        background_op = gate(t, 4.48, 5.82)
        pic(c, tabletop(1), 0, 0, W, H, background_op)
        if t < 4.7:
            return
        q = t - 4.73
        # A single architectural drawing. The three times are live chapter positions in this export.
        curve(
            c,
            [
                (-72, 820),
                (256, 663),
                (395, 604, 502, 610, 660, 608),
                (1195, 608),
                (1455, 618, 1684, 535, 2024, 328),
            ],
            alpha(blue, background_op),
            4.5,
            out(q / 3.12),
        )
        for j, (title, sub, at) in enumerate(
            [
                ("Windows 新手", "PCL2 便携版", 4),
                ("已有启动器", "导入标准 ZIP", 5),
                ("安卓手机", "Zalith 2", 6),
            ]
        ):
            tm = q - 0.58 * j
            grow = out(tm / 0.94)
            x = [368, 958, 1555][j]
            y = [628, 608, 568][j]
            if tm <= 0:
                continue
            dot(c, x, y, 13 * grow, white, teal, 4)
            line(c, (x, y - 13), (x, 533), teal, 2.7, grow)
            if j != 2:
                prop(c, computer, x, 260, 0.744, tm, grow)
                if j:
                    prop(c, page, x, 242, 0.36, t, gate(tm, 0.4, 1.2), "ZIP", True)
            else:
                prop(c, mobile, x, 229, 0.607, t, grow)
            small_word(
                c, title, x, 454 - (21 if j == 2 else 0), tm - 0.3, 498, angle=0, tone=ink, sz=53
            )
            small_word(c, sub, x, 512 - (21 if j == 2 else 0), tm - 0.62, 470, sz=42)
            hand(c, marks[at], x, y + 109, 68, (tm - 0.76) / 0.82, 425, navy, "c", 1, "Bold")
        leg(
            c,
            [
                (-72, 820),
                (256, 663),
                (395, 604, 502, 610, 660, 608),
                (1195, 608),
                (1455, 618, 1684, 535, 2024, 328),
            ],
            q,
            2.8,
            0xFF3ED2DC,
            8,
            0.88,
            0.68,
        )


# DESK ROUTES
def tiltbook(c, x, y, w, h, op, inkcol=navy, flips=0):
    # Three edges pass the same vanishing point. A little copper at the binding.
    xx = x - w * 0.5
    yy = y - h * 0.5
    shade(c, x, y + h * 0.57, w * 0.64, h * 0.067, 0.14 * op)
    for j in [2, 1, 0]:
        v = gate(op, 0.1 * j, 0.79 + j * 0.1)
        form(
            c,
            [
                (xx - 3 * j, yy + 7 * j),
                (x + w * 0.5 - 3 * j, yy + 7 * j),
                (x + w * 0.5 - 3 * j, y + h * 0.5 + 7 * j),
                (xx - 3 * j, y + h * 0.5 + 7 * j),
            ],
            pale if j else white,
            stone if j else inkcol,
            2.5,
            v,
        )
    line(c, (x, yy), (x, y + h * 0.5), mid, 3, op)
    for px in (-1, 1):
        for j in range(3):
            curve(
                c,
                [
                    (x + px * 8, yy + 28 + j * 17),
                    (x + px * 24, yy + 25 + j * 17, x + px * 44, yy + 26 + j * 17),
                ],
                mid,
                1.45,
                op,
            )
    if flips > 0:
        s = math.cos(pi * flips)
        form(
            c,
            [
                (x, yy),
                (x + w * 0.49 * s, yy - 55 * math.sin(flips * pi)),
                (x + w * 0.49 * s, y + h * 0.5 - 30 * math.sin(flips * pi)),
                (x, y + h * 0.5),
            ],
            pale,
            stone,
            2.3,
        )


def realclip(c, file, x, y, w, h, q=1):
    if q <= 0:
        return
    a = loadpic(file)
    s = min(w / a.width(), h / a.height())
    w1 = a.width() * s
    h1 = a.height() * s
    pic(c, a, x + (w - w1) / 2, y + (h - h1) / 2, w1, h1, q)


def pc_baseline(c, cx, y, k, name, q=1):
    # Edge to edge 16:9 capture. The launcher has a separate size and position in the VM.
    w = k * 448
    pic(c, "surround/" + name + ".png", cx - 224 * k, y - 154 * k, w, w * 9 / 16, q)


def launcher_prop(c, t, at):
    from workbench import hardware

    study(c, t, 1)
    # Frame the window within the computer, then follow the eye down to the taskbar.
    a, b, d = 312 / 60, 634 / 60, 990 / 60
    lift = herm((t - 0.13) / 1.4)
    x = mix(645, 683, lift)
    y = 87
    w = 1167
    h = w * 9 / 16
    hardware(c, x, y, w, gate(t, 0.01, 0.71))
    q = gate(t, d + 2.01, d + 3.04)
    pic(c, "surround/testing.png", x, y, w, h, gate(t, 0.24, 1.02))
    if q:
        pic(c, "surround/neo4.png", x, y, w, h, q)
    word = 308
    s = (w / 1920, x, y)
    # Icon, window border and task bar are all measured in the same capture.
    wfocus = place(s, (530, 264, 860, 507))
    task = place(s, (639, 1040, 48, 40))
    if t < b:
        m = gate(t, 0.81, 1.58) * (1 - gate(t, b - 0.7, b))
        atom(c, *wfocus, t - 0.84, m, 0xFFFFC957)
        hand(c, "启动器", word, 264, 78, (t - 0.52) / 0.88, 511, ink, "c", m, "Bold")
        hand(c, "PCL2", word, 347, 59, (t - 1.03) / 0.76, 526, teal, "c", m)
        cols = gate(t, a - 0.73, a + 0.23)
        first = gate(t, 1.38, 2.04) * (1 - cols)
        if first:
            pic(c, "surround/testing.png", word - 229, 433, 458, 129, first, (530, 263, 195, 55))
            hand(c, "认窗口顶部的名称", word, 647, 44, (t - 1.5) / 0.79, 560, ink, "c", first)
        if cols:
            hand(c, "安装整合包", word, 493, 52, (t - a + 0.39) / 0.91, 481, navy, "c", m)
            hand(c, "打开游戏", word, 581, 52, (t - a - 0.24) / 0.79, 481, navy, "c", m)
        leg(c, [(545, 313), (613, 306, 590, 426, 657, 440)], t, 1.05, teal, 4, 1.4, 1.39)
    elif t < d:
        me = t - b
        m = gate(me, 0, 0.43) * (1 - gate(t, d - 0.61, d - 0.02))
        hand(c, "任务栏", word, 273, 79, me / 0.76, 514, ink, "c", m, "Bold")
        hand(c, "找相同的图标", word, 362, 46, (me - 0.39) / 0.82, 535, teal, "c", m)
        pic(c, "surround/testing.png", word - 248, 450, 496, 123, m, (542, 1038, 170, 42))
        r = place(
            (496 / 170, word - 248 - 542 * 496 / 170, 450 - 1038 * 496 / 170), (640, 1040, 46, 40)
        )
        atom(c, *r, me - 0.93, m, 0xFFFFC957)
        atom(c, *task, me - 0.65, m, 0xFFFFC957)
        curve(
            c,
            [(555, 579), (617, 608, 550, 740, 645, 740)],
            teal,
            4,
            gate(me, 0.29, 1.87),
            gate(me, 4.24, 5.04),
        )
        # This is a location cue only, no click while the active window is in front.
        hand(c, "窗口被挡住时再点", word, 681, 45, (me - 1.48) / 0.88, 532, navy, "c", m)
    else:
        me = t - d
        flight = herm((me - 0.45) / 1.71)
        if flight < 1:
            prop(
                c,
                page,
                309 + 510 * flight,
                426 - 85 * sin(pi * flight),
                1.01 - 0.56 * flight,
                t,
                gate(me, 0.02, 0.5) * (1 - gate(flight, 0.61, 1)),
                "ZIP",
                True,
                angle=-4 + 8 * flight,
            )
            hand(c, "整合包", word, 725, 55, (me - 0.24) / 0.7, 491, navy, "c", 1 - flight)
        if me > 1.53:
            hand(c, "游戏窗口", word, 357, 72, (me - 1.7) / 0.79, 535, ink, "c", 1, "Bold")
            hand(c, "Minecraft  Java 版", word, 458, 49, (me - 1.93) / 0.84, 566, teal, "c")
            atom(c, *place(s, (530, 264, 860, 515)), me - 2.74, q, 0xFFFFCC6D)


def travelling_file(c, t, left, right, boundary, L, nouns=None, mode="move"):
    study(c, t, 1 if mode in ("backup", "move") else 0)
    g = gate(t, boundary - 1.62, boundary + 1.29)
    s = 1.27 - 0.19 * math.sin(g * pi)
    x1 = 687 - g * 237
    x2 = 1463 - g * 183
    y1 = 502 + 22 * g
    y2 = 449 + 31 * g
    light = out(t / 0.86)
    binary = mode == "two"
    for j, (x, y, word) in enumerate([(x1, y1, left), (x2, y2, right)]):
        tm = t - (0.21 if binary else max(1.26, boundary - 2.65)) if j else t
        q = out(tm / 1.13)
        if q <= 0:
            continue
        angle = 2.25 if j else -2.45
        if mode == "files":
            prop(c, page, x, y, 1.55, tm, q, "ZIP", True, angle=angle)
            hand(c, word, x, y + 330, 44, (tm - 0.61) / 0.96, 654, ink, "c")
        else:
            contents = "ZIP" if mode == "two" and j == 0 else " "
            prop(
                c,
                folder,
                x,
                y,
                s + (g if j else 1 - g) * 0.16,
                tm,
                q,
                word,
                contents if mode == "two" else "",
                j == 0,
                angle=angle,
            )
            if j == 0 and mode != "two":
                for k in range(3):
                    prop(
                        c,
                        page,
                        x - 110 + k * 99,
                        y - 178 - 27 * math.sin(k * 2),
                        0.56,
                        t,
                        gate(t, 0.57 + 0.2 * k, 1.43 + 0.21 * k),
                        ["配置", "地图", "存档"][k],
                        False,
                        angle=k * 6 - 7,
                    )
        if nouns and len(nouns) > j:
            small_word(
                c,
                nouns[j],
                x,
                144 if mode == "files" else y + 300,
                tm - 0.85,
                640,
                1,
                0,
                teal if j else navy,
                50,
            )
    if mode in ("move", "backup"):
        if mode == "move":
            if t >= boundary - 1.25:
                for k, n in enumerate(["模组", "设置", "存档"]):
                    prop(
                        c,
                        page,
                        x2 - 117 + 117 * k,
                        y2 - 161 - 29 * math.sin(k * 2),
                        0.6,
                        t,
                        gate(t, boundary - 0.9 + 0.19 * k, boundary + 0.48 + 0.19 * k),
                        n,
                        False,
                        angle=(-7 + k * 7),
                    )
                line(c, (923, 223), (923, 711), alpha(mid, g), 2, g)
        else:
            for j, k in enumerate(["配置", "地图", "存档"]):
                q = smooth((t - boundary + 1.42 - j * 0.55) / 3.47)
                if q == 0:
                    continue
                cx = mix(x1, x2, q) + j * 109 - 102
                cy = mix(y1, y2, q) - 183 - 150 * math.sin(pi * q)
                prop(
                    c, page, cx, cy, 0.62, t, 1, k, False, angle=7 * (j - 1) + 6 * math.sin(pi * q)
                )
            leg(
                c,
                [(540, 313), (638, 174, 1026, 49, 1285, 308)],
                t,
                1.91,
                teal,
                6,
                boundary - 1.41,
                1.28,
            )
            if t > boundary + 2.27:
                checkmark(c, 1565, 443, 56, gate(t, boundary + 2.27, boundary + 3.01), teal, 8)
    if mode == "files":
        x = mix(x1, x2, g)
        marking = 0 if g < 0.5 else 1
        if len(nouns) > 1:
            line(c, (x - 176, 725), (x + 176, 725), hydro, 4, out(t / 0.76))
    if mode == "two":
        guide_cursor(
            c,
            *pointer_move((x1, y1 + 92), (x2, y2 + 73), g),
            max(0, t - boundary - 1.36),
            False,
            1.1,
            gate(t, 0.9, 2.3),
        )


def packages(c, i, t, marks):
    study(c, t, 0)
    k = (i.ch, i.index)
    L = i.frames / 60
    cut = i.local[1] / 60
    to = gate(t, cut - 1, cut + 1.24)
    if k == (1, 5) or k == (1, 6):
        portable = i.index == 5
        plane = gate(t, 1.13, 4.12)
        z = gate(t, cut + 0.22, min(cut + 3.5, L - 0.43))
        ax = 788 - 286 * plane
        if portable:
            # the external file opens, revealing an ordinary folder and a starter
            prop(
                c,
                page,
                ax,
                414,
                1.56 - 0.28 * z,
                t,
                out(t / 0.86),
                "ZIP",
                True,
                angle=-5 + 6 * plane,
            )
            label(c, (ax, 656), (ax, 788), "PCL2 便携版", "64 位 Windows", t - 0.69, 620, 56)
            prop(
                c,
                folder,
                1378 - 126 * z,
                496,
                1.26,
                t,
                gate(t, 1.3, 2.75),
                "解压后的文件夹",
                "CMD" if z > 0.02 else "",
                False,
                angle=3,
            )
            if z > 0.25:
                small_word(c, "Start-Motiquies.cmd", 1262, 799, t - cut - 0.97, 663, z, 0, navy, 48)
        else:
            prop(c, computer, 1360, 485, 1.53, t, gate(t, 1.47, 2.79), "", 0)
            prop(
                c,
                page,
                mix(ax, 1360, z),
                453 - 83 * math.sin(z * pi),
                1.5 - 0.89 * z,
                t,
                out(t / 0.86),
                "ZIP",
                True,
                angle=-4 + 6 * plane,
            )
            label(
                c,
                (ax, 658),
                (ax, 783),
                "标准 ZIP",
                "保留原样导入",
                t - 0.82,
                526,
                53,
                0,
                False,
                1 - gate(z, 0.04, 0.50),
            )
            if z > 0:
                box(c, 1094, 601, 517, 10, 5, ice)
                box(c, 1094, 601, 517 * z, 10, 5, teal)
            small_word(c, "Prism   /   HMCL   /   PCL2", 1363, 814, t - 2, 637, 1, 0, navy)
        leg(c, [(526, 419), (845, 284, 978, 360, 1157, 435)], t, 1.89, teal, 3.64, cut - 0.3, 0.84)
        hand(
            c,
            "电脑    " + marks[4 if portable else 5],
            960,
            136,
            57,
            (t - 1.05) / 0.89,
            930,
            ink,
            "c",
        )
        return
    if k == (5, 1) or k == (12, 2):
        travelling_file(
            c,
            t,
            "PCL2-portable.zip",
            "CurseForge.zip",
            cut,
            L,
            ["便携版先解压", "标准包直接导入"],
            "files",
        )
        return
    if k in [(1, 7), (6, 2)]:
        mobile_x = 1490
        prop(c, mobile, mobile_x, 436, 1.71, t, out(t / 0.92), "", 0)
        small_word(
            c,
            "安卓手机    " + (marks[6] if i.ch == 1 else "Zalith 2"),
            1490,
            862,
            t - 0.82,
            660,
            1,
            0,
            navy,
            48,
        )
        for j, (tag, word) in enumerate(
            [("APK", "Zalith 2"), ("APK", "渲染器"), ("ZIP", "标准包")]
        ):
            kick = out((t - 0.14 - j * 0.39) / 1.1)
            v = gate(t, cut - 1.32 + j * 1.5, cut + 0.58 + j * 1.5)
            x = mix(367 + 334 * j, mobile_x - 68, gate(v, 0.13, 1))
            y = mix(388, 306 + 139 * j, v) - (266 if j < 2 else 107) * math.sin(pi * v) ** 0.81
            prop(
                c,
                page,
                x,
                y,
                1.04 - 0.68 * out(v * 2.5),
                t,
                kick,
                tag,
                tag == "ZIP",
                angle=(1 - j) * -4 * (1 - v),
            )
            if v < 0.99:
                hand(
                    c,
                    word,
                    367 + 334 * j,
                    627,
                    49,
                    (t - 0.84 - 0.39 * j) / 0.9,
                    350,
                    navy,
                    "c",
                    1 - v,
                )
            if v > 0.72:
                small_word(
                    c,
                    word,
                    mobile_x + 54,
                    316 + 139 * j,
                    t - cut + 0.42 - j * 1.5,
                    127,
                    gate(v, 0.72, 0.94),
                    0,
                    navy,
                    31,
                )
        small_word(c, "两个 APK 安装    一份 ZIP 导入", 659, 814, t - 1.98, 1100, 1, 0, teal, 52)
        return
    # Three unlike files. Pages emerge at different times with their correct extension.
    for j, p in enumerate(i.params[:3]):
        tag, _, cap = p.partition("/")
        tm = t - 0.53 * j
        z = out(tm / 1.05)
        x = [417, 960, 1503][j]
        y = [486, 427, 486][j]
        prop(c, page, x, y + 93 * (1 - z), 1.29, tm, z, tag, tag == "ZIP", angle=j * 3 - 3)
        small_word(c, cap, x, 779, tm - 0.76, 494, 1, 0, navy, 46)
    small_word(
        c, i.keys[0], 960, 134, t - 0.49, 1414, 1 - gate(t, cut - 0.5, cut + 0.003), 0, teal, 52
    )
    small_word(c, i.keys[-1], 960, 134, t - cut + 0.15, 1456, 1, 0, teal, 52)


# PACKAGE ACTIONS
def physical_key(c, x, y, ww, hh, cap, dep, enter=1):
    if enter <= 0:
        return
    x -= ww / 2
    y -= hh * 0.5
    # Key travel is always down, without moving the lettering independently.
    y += dep * 10
    rise = 17 - 10 * dep
    inkfill = rgb(white, 0xFF90E4E4, dep)
    box(c, x, y + rise, ww, hh, 14, rgb(0xFFDEEBFA, 0xFF4DAEBF, dep), navy, 2.8, enter)
    box(c, x, y, ww, hh, 14, inkfill, navy, 2.8, enter)
    box(c, x + 9, y + 6, ww - 18, hh - 15, 11, None, alpha(blue, 0.28), 1.3, enter)
    if enter > 0.48:
        if cap == "Win":
            for j in range(4):
                dx = x + ww * 0.5 - 32 + 34 * (j % 2)
                dy = y + hh * 0.5 - 33 + 33 * (j // 2)
                form(
                    c,
                    [(dx, dy + 3), (dx + 31, dy), (dx + 31, dy + 30), (dx, dy + 31)],
                    navy,
                    None,
                    0,
                    gate(enter, 0.4, 0.8),
                )
        else:
            centered(
                c,
                cap,
                x + ww * 0.5,
                y + hh * 0.46,
                min(57, hh * 0.5),
                charcoal,
                "Medium",
                ww - 25,
                gate(enter, 0.54, 0.96),
            )


def finger(c, x, y, q, sc=1, sense=-1):
    # Tip / proximal joint / thenar and bent knuckles.
    c.save()
    c.translate(x, y)
    c.scale(sc * sense, sc)
    c.rotate(q * 3 - 8)
    # A loose sleeve runs out of frame when the fingertip reaches the top of the handset.
    form(
        c,
        [
            (-12, 417),
            (175, 439),
            (258, 768, 317, 1005, 395, 1440),
            (14, 1470),
            (-26, 865, -20, 671, -12, 417),
        ],
        0xFFDFEDF7,
        blue,
        4.6,
    )
    form(
        c,
        [
            (-23, 470),
            (-48, 356, -88, 312, -100, 251),
            (-112, 197, -136, 142),
            (-130, 105, -96, 130, -65, 184),
            (-38, 215),
            (-34, 178, -28, 36),
            (-20, -13, 17, -8, 26, 29),
            (32, 150),
            (48, 124, 91, 132, 92, 158),
            (131, 141, 151, 166, 154, 194),
            (211, 188, 228, 268, 192, 351),
            (180, 398),
            (176, 498),
        ],
        0xFFF6FBFF,
        navy,
        3.8,
    )
    for pts in [
        [(26, 125), (30, 195)],
        [(92, 153), (94, 214)],
        [(154, 193), (148, 248)],
        [(-16, 98), (13, 100)],
        [(-18, 108), (15, 110)],
        [(-35, 222), (2, 216, 23, 240)],
    ]:
        curve(c, pts, mid, 2.2)
    box(c, -18, 16, 36, 47, 14, 0xFFE6F2FE, stone, 2.15)
    form(c, [(-34, 444), (181, 468), (187, 530), (-32, 506), (-34, 444)], white, navy, 4.3)
    curve(c, [(-31, 489), (181, 512)], mid, 2.8)
    dot(c, 137, 496, 8, ice, blue, 2.4)
    c.restore()


def keyboard(c, i, t, extra=None):
    L = i.frames / F
    cut = i.local[1] / 60
    multi = (i.ch, i.index) == (1, 10)
    if multi:
        code = "Ctrl+C" if t < cut else "Ctrl+V" if t < cut + (L - cut) * 0.56 else "Enter"
        timer = t if t < cut else t - cut if "V" in code else t - cut - 0.56 * (L - cut)
        detail = "复制" if t < cut else ("粘贴" if "V" in code else "回车确认")
    else:
        code = i.params[0]
        timer = t
        detail = i.params[1]
    if extra:
        code, detail = extra
    study(c, t, 3)
    ks = code.split("+")
    score = out(t / 0.87)
    # Overhead line-drawn keybed. Other keys are always in the correct row.
    alphas = [
        "Esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12",
        "1 2 3 4 5 6 7 8 9 0 - = Backspace",
        "Tab Q W E R T Y U I O P [ ]",
        "Caps A S D F G H J K L ; ' Enter",
        "Shift Z X C V B N M , . / Shift",
        "Ctrl Win Alt Space Alt Fn Ctrl",
    ]
    widths = {
        "Tab": 1.48,
        "Caps": 1.8,
        "Enter": 1.96,
        "Ctrl": 1.4,
        "Alt": 1.4,
        "Space": 6,
        "Backspace": 1.6,
        "Shift": 2.2,
        "Win": 1.42,
    }
    z = 0.837 + 0.012 * gate(t, 0.5, L - 0.8)
    c.save()
    c.translate(960, 549)
    c.rotate(-1.2 + 0.69 * gate(t, 0.8, L - 0.6))
    c.scale(z, z)
    box(c, -844, -384, 1688, 785, 41, ice, navy, 4, score)
    box(c, -844, -391, 1688, 783, 41, white, navy, 4, score)
    points = {}
    on = {}
    for row, arr in enumerate(alphas):
        ids = arr.split()
        unit = 1589 / sum(widths.get(w, 1) for w in ids)
        x = -794
        for col, name in enumerate(ids):
            size = unit * widths.get(name, 1)
            cx = x + size * 0.5
            cy = -315 + 125 * row
            use = name in ks and name not in points
            depress = 0.0
            if use:
                keyidx = ks.index(name)
                start = 0.95 + keyidx * 0.84 if not multi or timer == t else 0.36 + keyidx * 0.49
                last = 1.25 if timer < cut and multi else 1.11
                hit = (
                    start
                    + (len(ks) - 1 - keyidx) * (0.84 if not multi or timer == t else 0.49)
                    + last
                )
                depress = gate(timer, start, start + 0.24) * (1 - gate(timer, hit, hit + 0.31))
                points[name] = (cx, cy)
                on[name] = depress
            q = out((t - 0.21 - row * 0.03 - col * 0.015) / 0.79)
            physical_key(c, cx, cy, size - 10, 96, name, depress, q)
            if use:
                box(
                    c,
                    cx - size * 0.5 + 5,
                    cy - 49 + depress * 10,
                    size - 10,
                    98,
                    13,
                    None,
                    teal,
                    4,
                    q,
                )
            x += size
    for j, name in enumerate(ks):
        if name not in points:
            continue
        x, y = points[name]
        dv = on[name]
        if dv > 0:
            dot(c, x, y + dv * 10, 59 + 19 * dv, None, alpha(teal, 0.69), 2.9)
            if y < 180 and len(ks) < 3:
                finger(c, x + 18, y + 32 + 10 * dv + (1 - dv) * 460, dv, 0.71, 1)
    c.restore()
    g = gate(t, 0.43, 1.13)
    # Keep both the action and the key names above the entire keyboard.
    emphasis = detail if t >= cut or multi else code.replace("+", "  +  ")
    my = 104 if not multi else 140
    note = detail if not multi and t < cut else i.keys[min(int(t > cut), len(i.keys) - 1)]
    if not multi:
        emphasis = code.replace("+", "  +  ")
    elif code != "Enter":
        emphasis = code.replace("+", "  +  ") + "      " + detail
    else:
        emphasis = "Enter      回车"
    w = max(408, min(1510, max(measure(emphasis, 73, "Bold"), measure(note, 46, "Medium")) + 126))
    haze(c, 956, 102, w * 0.87, 146, white, g)
    hand(
        c,
        emphasis,
        960,
        my - 17,
        69,
        ((timer if multi else t) - 0.113) / 0.51,
        1340,
        ink,
        "c",
        1,
        "Bold",
    )
    if not multi:
        small_word(
            c, note, 960, my + 51, t - 0.54 if t < cut else t - cut + 0.21, 1368, 1, 0, teal, 45
        )


def on_mouse(c, i, t):
    study(c, t, 2)
    base = i.ch == 1
    L = i.frames / F
    split = i.local[1] / F
    if base:
        b = [0, split * 0.52, split, split + (L - split) * 0.524, L]
        m = sum(x <= t for x in b[1:-1])
        s = t - b[m]
        name = ["left", "twice", "right", "wheel"][m]
        a = ["单击左键", "连续按两下", "右击", "向后滚动"][m]
        b = ["按一下就松开", "原处双击", "打开菜单", "网页向下移动"][m]
    else:
        name = "left" if t < split else "right"
        s = t % split if t < split else t - split
        a = "鼠标左键" if name == "left" else "鼠标右键"
        b = "攻击或挖掘" if name == "left" else "使用或放置"
    cx = 690 - 128 * gate(t, 0.13, L - 0.21)
    cy = 449
    curve(c, [(cx - 16, 164), (cx - 34, -36, cx + 284, 18, 1116, -85)], blue, 5, out(t / 0.96))
    prop(
        c,
        mouse,
        cx,
        cy,
        1.69,
        s if name == "wheel" else min(2.1, max(0, s - 0.45)),
        gate(t, 0, 0.85),
        name,
        angle=-4.3,
    )
    x = cx + (-103 if name in ["left", "twice"] else 88 if name == "right" else -9)
    label(c, (x, cy - 129), (1311, 400), a, b, s + 0.23, 644, 78, -2.1)
    if name == "wheel":
        for j in range(3):
            arrow(
                c,
                1259 + j * 55,
                545 + 57 * sin(s * 3),
                1259 + j * 55,
                691 + 57 * sin(s * 3),
                teal,
                4,
            )
    else:
        guide_cursor(c, 1240, 659, (s - 0.45) / 0.82, False, 1.83, gate(s, 0.01, 0.57))
        if name == "twice":
            guide_cursor(c, 1240, 659, (s - 0.92) / 0.85, False, 1.83, gate(s, 0.75, 1))


# PHYSICAL CONTROLS
