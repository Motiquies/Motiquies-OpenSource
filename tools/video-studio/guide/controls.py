"""Studio models for the physical controls. Their transforms never change the native UI.
The keyboard is a 15-unit compact layout with a separated function row.
Temporal coordinates are in seconds; switch depth can be rendered at any frame rate.
"""

from pen import *
import folio as mat
from bisect import bisect_right

DARK = 0xFF213C52
BORDER = 0xFF335A75
SOFT = 0xFFADC6D7
ICE = 0xFFE0EBF1
WATER = 0xFF008780
LIGHT = 0xFF6CEBD9
VIO = 0xFF6263AD
UNIT = 87.0
KX = 1392
KY = 634


def deckfill(c, x, y, w, h, r, lo, hi):
    c.drawRoundRect(R(x, y, w, h), r, r, grad(x, y, x, y + h, lo, hi))


def keyloc():
    loc = {}

    def place(row, names, widths, at=0):
        j = at
        for name in names:
            width = widths.get(name, 1)
            if name[0] != "_":
                loc[name] = (
                    43.5 + j * UNIT,
                    36 + (85 * row) + (17 if row else 0),
                    UNIT * width - 5,
                    71 if row else 62,
                )
            j += width
        assert abs(j - 15) < 0.0001, (row, j)

    place(
        0,
        [
            "Esc",
            "_0",
            *("F" + str(n) for n in range(1, 5)),
            "_1",
            *("F" + str(n) for n in range(5, 9)),
            "_2",
            *("F" + str(n) for n in range(9, 13)),
        ],
        {"_0": 1, "_1": 0.5, "_2": 0.5},
    )
    place(1, list("\u00601234567890-=") + ["Backspace"], {"Backspace": 2})
    place(2, ["Tab"] + list("QWERTYUIOP[]") + ["\\"], {"Tab": 1.5, "\\": 1.5})
    place(3, ["Caps"] + list("ASDFGHJKL;'") + ["Enter"], {"Caps": 1.75, "Enter": 2.25})
    place(4, ["Shift"] + list("ZXCVBNM,./") + ["Shift_R"], {"Shift": 2.25, "Shift_R": 2.75})
    place(
        5,
        ["Ctrl", "Win", "Alt", "Space", "Alt_R", "Fn", "Menu", "Ctrl_R"],
        dict(
            Ctrl=1.25, Win=1.25, Alt=1.25, Space=6.25, Alt_R=1.25, Fn=1.25, Menu=1.25, Ctrl_R=1.25
        ),
    )
    return loc


LOC = keyloc()


def keytop(c, cap, dep=0, sel=0, color=WATER):
    x, y, w, h = LOC[cap]
    y0 = y
    v = dep
    cap = cap.split("_")[0]
    y += 11.0 * v
    face = rgb(
        0xFFFEFEFE if len(cap) == 1 else 0xFFEDF5FA, rgb(color, 0xFFF2FFFC, 0.68 - 0.68 * v), sel
    )
    ink = rgb(DARK, white, v)
    edge = rgb(BORDER, color, sel)
    # The stem and the sides remain in the switch well when the key is pressed.
    box(c, x - 0.5, y0 + 5, w + 1, h + 11, 10, 0xFF55758C)
    box(c, x + 1, y0 + 4, w - 2, h + 10, 10, rgb(0xFFA0B9CB, color, sel), DARK, 1.4)
    box(c, x + 1, y, w - 2, h, 11, face, edge, 1.68 + 1.1 * sel)
    deckfill(c, x + 4, y + 2, w - 8, h - 7, 10, rgb(white, face, 0.35 + v * 0.65), face)
    # Slight top lip and a front bevel.
    line(c, (x + 11, y + 4), (x + w - 11, y + 4), rgb(white, face, v), 1.3)
    line(c, (x + 12, y + h - 4), (x + w - 12, y + h - 4), rgb(0xFFCCDAE5, edge, sel * 0.83), 0.81)
    cx = x + w * 0.5
    cy = y + h * 0.484
    if cap == "Win":
        for a in (-1, 1):
            for b in (-1, 1):
                box(c, cx + a * 9 - 7.5, cy + b * 9 - 7.5, 15, 15, 1.15, ink)
    elif cap == "Space":
        line(c, (cx - 98, cy + 12), (cx + 98, cy + 12), rgb(SOFT, ink, sel), 2.7)
    elif cap == "Backspace":
        line(c, (cx - 31, cy), (cx + 30, cy), ink, 3.5)
        curve(c, [(cx - 18, cy - 12), (cx - 31, cy), (cx - 18, cy + 12)], ink, 3.6)
    else:
        centered(
            c,
            cap,
            cx,
            cy,
            (36 if len(cap) == 1 else 29 if len(cap) < 4 else 27),
            ink,
            "Bold" if sel else "Medium",
            w - 12,
        )
    if sel:
        box(c, x - 1.5, y0 - 2, w + 3, h + 19, 13, None, alpha(color, 0.83 * sel), 3.7)
        box(c, x + 10, y0 + h + 7, w - 20, 4, 2, alpha(LIGHT if v > 0.69 else color, sel))


@lru_cache(1)
def deck():
    b, s, c = surface(KX, KY)
    c.clear(0)
    mat.drop(c, 19, 30, 1354, 565, 35, 1)
    box(c, 19, 37, 1354, 561, 34, 0xFF7B9BAD, DARK, 4.2)
    box(c, 19, 13, 1354, 569, 34, 0xFFF4FAFF, DARK, 4.4)
    deckfill(c, 23, 16, 1346, 561, 31, 0xFFFCFEFF, 0xFFCDDFEA)
    box(c, 34, 27, 1321, 544, 21, 0xFFBDCFDB, 0xFF97B4C7, 1.5)
    # A narrow controller light in the gap beside Esc.
    for j in range(3):
        dot(c, 154 + 18 * j, 74, 5.5, WATER if j == 0 else 0xFF91AAB9)
    for k in LOC:
        keytop(c, k)
    return s.makeImageSnapshot()


def pulse(t, on, off, width=0.115):
    return gate(t, on - width, on + 0.019) * (1 - gate(t, off, off + width))


def keys(c, cx, cy, w, events, t, see=(), angle=0):
    # Events are (switch, point of contact, release). The other keys stay still.
    scale = w / KX
    save(c, cx, cy, scale, angle)
    c.translate(-KX / 2, -299)
    pic(c, deck(), 0, 0, KX, KY)
    a = {}
    for k, when, end in events:
        if k not in LOC:
            raise ValueError(k)
        sel = gate(t, when - 0.54, when - 0.185) * (1 - gate(t, end + 0.075, end + 0.42))
        dep = pulse(t, when, end, min(0.120, (end - when) * 0.64))
        if sel > 0.001 and (k not in a or sel > a[k][1]):
            a[k] = dep, sel
    for k in see:
        if k not in a:
            a[k] = (0, 0.42)
    for k, (dep, sel) in a.items():
        primary = k not in ("Ctrl", "Shift", "Alt", "Win")
        keytop(c, k, dep, sel, 0xFF007A83 if primary else 0xFF3169AC)
    c.restore()


def clickenv(t, x, width=0.15):
    return gate(t, x - 0.054, x + 0.01) * (1 - gate(t, x + width - 0.07, x + width + 0.041))


def mousebutton(c, sign, dep, selected):
    c.save()
    c.scale(sign, 1)
    ps = [
        (4, -199),
        (74, -202, 124, -173, 128, -103),
        (130, -78, 128, -56, 123, -29),
        (93, -18, 38, -22, 4, -29),
    ]
    c.drawPath(path(ps, True), paint(0xFF618398))
    c.translate(0, -4 + dep * 7)
    a = rgb(0xFFFCFFFF, rgb(0xFF83EEDF, 0xFF05A89F, dep), selected)
    b = rgb(0xFFE1EDF4, rgb(0xFF60D1CF, 0xFF00787B, dep), selected)
    c.drawPath(path(ps, True), grad(24, -198, 120, -27, a, b))
    stroke(c, path(ps, True), rgb(BORDER, 0xFF006D6C, selected), 3.15)
    curve(c, [(15, -191), (64, -193, 110, -165, 117, -117)], alpha(white, 0.75), 2.2)
    if selected > 0.04:
        line(c, (40, -49), (91, -49), alpha(WATER if dep < 0.5 else white, selected), 5.4)
    c.restore()


def mouse(c, cx, cy, w, side, t, contacts=(), turn=0, tilt=-3, *, label=True):
    # Only a physical scroll event can advance the wheel. Callers can reuse
    # their timeline for clicks without moving the independently mounted drum.
    turn = turn if side == "wheel" else 0.0
    z = w / 288
    save(c, cx, cy, z, tilt)
    dep = max((clickenv(t, a, 0.127 if len(contacts) > 1 else 0.175) for a in contacts), default=0)
    reach = gate(t, -0.06, 0.33)
    # Wireless housing keeps focus on the two buttons.
    body = [
        (0, -205),
        (99, -204, 130, -165, 130, -82),
        (128, -28, 114, -26, 126, 27),
        (145, 146, 111, 209, 0, 216),
        (-111, 209, -145, 146, -126, 27),
        (-114, -26, -128, -28, -130, -82),
        (-130, -165, -99, -204, 0, -205),
    ]
    c.save()
    c.translate(3, 13)
    form(c, body, 0xFF91AFC4, DARK, 3.7)
    c.restore()
    c.drawPath(path(body, True), grad(-133, 84, 136, 11, 0xFFCCDDE9, 0xFFFCFFFF, 0xFFD5E5ED))
    stroke(c, path(body, True), DARK, 4)
    mousebutton(
        c, -1, dep if side in ("left", "double") else 0, reach if side in ("left", "double") else 0
    )
    mousebutton(c, 1, dep if side == "right" else 0, reach if side == "right" else 0)
    curve(c, [(-120, -13), (-49, -2, 55, -1, 120, -13)], SOFT, 1.6)
    # Wheel groove and rotating ribs.
    box(c, -21, -164, 42, 111, 19, 0xFF264056, DARK, 2)
    deckfill(
        c,
        -14,
        -154,
        28,
        89,
        12,
        0xFFAFCBD8 if side != "wheel" else LIGHT,
        WATER if side == "wheel" else 0xFF698597,
    )
    for k in range(12):
        u = (k / 12 + turn) % 1
        y = -110 - 40 * math.cos(u * pi)
        line(c, (-9, y), (9, y), alpha(0xFF15394A, 0.85 * math.sin(pi * u)), 2.1)
    if side == "wheel":
        y = -20 + min(1, turn) * 22
        curve(c, [(0, y - 19), (0, y + 53)], WATER, 5)
        curve(c, [(-17, y + 36), (0, y + 56), (17, y + 36)], WATER, 5)
    for a in contacts:
        q = (t - a) / 0.46
        if 0 < q < 1 and side != "wheel":
            x = -68 if side in ("left", "double") else 68
            dot(c, x, -109, 12 + 40 * out(q), None, alpha(white, 1 - q), 3.69)
            dot(c, x, -109, 8, alpha(white, 1 - q))
    if label:
        centered(c, "Motiquies", 0, 139, 23, 0xFF68839A, "Bold", 138)
    c.restore()


MINI = (55.0, 139.0, 829.0, 714.0)
SHOW = (61.0, 147.0, 1160.0, 706.0)


def badge(c, center, y, w, code, verb, detail, t, theme=WATER, *, detail_time=None):
    from choreography import arrive, words

    a = arrive(t + 0.027, 0, 0.32)
    if not a:
        return
    y += 13 * (1 - a)
    h = 171
    x = center - w * 0.5
    mat.card(c, x, y, w, h, 24, white, a)
    n = min(w - 155, measure(code, 46, "Bold")) + 54
    ink = arrive(t, 0.018, 0.24)
    box(c, x + 24, y + 23, n, 71, 16, alpha(mat.pair(theme, white, 0.917), ink))
    centered(c, code, x + 24 + n / 2, y + 58, 46, theme, "Bold", n - 36, ink)
    words(
        c,
        tx,
        t,
        verb,
        x + n + 46,
        y + 71,
        39,
        mat.deep,
        "Bold",
        "l",
        max(113, w - n - 66),
        op=a,
        wait=0.045,
        length=0.26,
        lift=6,
        dx=6,
    )
    words(
        c,
        tx,
        t if detail_time is None else detail_time,
        detail,
        x + 31,
        y + 139,
        33,
        mat.slate,
        "Medium",
        "l",
        w - 62,
        op=a,
        wait=0.04,
        length=0.24,
        lift=8,
    )


def teach_mouse(pl, c, fr):
    from cinema import (
        take_at,
        movie,
        picture,
        camera,
        where,
        aspect,
        blendpose,
        place,
        atom,
        inside,
    )

    i = pl.i
    t = fr / 60
    v, u, n = take_at(i, fr)
    j, age, span = where(i, fr)
    m = (0 if not v.start else 1) + 2 * j
    side = ["left", "double", "right", "wheel"][m]
    hit = [(1.54,), (1.94, 2.16), (2.03,), ()][m]
    turn = (
        (gate(u, 0.41, 1.25) * 0.36 + gate(u, 1.21, 1.62) * 0.25 + gate(u, 1.65, 2.12) * 0.39)
        if side == "wheel"
        else 0.0
    )
    mat.bed(c, 1, t)
    img = movie(pl, v, u)
    w, h = img.width(), img.height()
    goal = camera(w, h, v.rect, v.lens, SHOW)
    a = 0.56 + 0.44 * herm(u / 0.96)
    # Reveal the menu when the button bottoms out.
    p = blendpose(aspect(w, h, SHOW), goal, a)
    if m == 2:
        e = herm((u - 1.83) / 0.64)
        p = blendpose(p, camera(w, h, None, (224, 99, 465, 490), SHOW), e)
    picture(c, img, p, w, h, SHOW)
    if v.rect and v.time(u) < v.hide:
        r = place(p, v.rect)
        if inside(r, SHOW):
            atom(
                c,
                *r,
                u - 0.08,
                gate(u, 0.14, 0.38) * (1 - gate(v.time(u), v.hide - 0.11, v.hide)),
                0xFF009D99,
            )
    # The tool lives on the tabletop and remains the same scale between actions.
    mouse(c, 1542, 399, 293, side, u, hit, turn, -3)
    bits = [
        ("左键", "单击", "按一下，松开"),
        ("左键", "双击", "对准文件夹，快速按两下"),
        ("右键", "右击", "按一下就松开，菜单会出现"),
        ("滚轮", "向后滚", "往手心方向滚动"),
    ][m]
    badge(c, 1544, 683, 600, *bits, u)
    mat.head(c, i, i.heading, v.title, "", v.what, t, 0, fr / i.frames)


def teach_keys(pl, c, fr):
    from cinema import take_at, movie, picture, camera, where, place, atom, inside

    i = pl.i
    t = fr / 60
    v, u, n = take_at(i, fr)
    j, age, span = where(i, fr)
    mat.bed(c, 1, t)
    if not j:
        events = [("Ctrl", 1.24, 4.51), ("C", 2.93, 3.96)]
        code = "Ctrl + C"
        word = "复制"
        detail = (
            "先按住左下角的 Ctrl"
            if u < 2.35
            else "再按一下 C，保持 Ctrl 按下"
            if u < 4.14
            else "先松开 C，再松开 Ctrl"
        )
        hot = ["Ctrl", "C"]
    elif u < 2.43:
        events = [("Ctrl", 0.35, 1.82), ("V", 0.99, 1.41)]
        code = "Ctrl + V"
        word = "粘贴"
        detail = "先按住 Ctrl，再按一下 V"
        hot = ["Ctrl", "V"]
    else:
        events = [("Enter", 3.18, 3.80)]
        code = "Enter"
        word = "回车"
        detail = "确认内容后，按一下回车键"
        hot = ["Enter"]
    m = herm((t - 0.77) / 1.21)
    if m > 0:
        img = movie(pl, v, u)
        w, h = img.width(), img.height()
        slot = (61 - 871 * (1 - m), 161, 819, 479)
        lens = v.lens if not j else (476, 71, 542, 156)
        p = camera(w, h, v.rect, lens, slot)
        if j and u > 2.64:
            from cinema import blendpose

            p2 = camera(w, h, None, (80, 35, 1084, 194), slot)
            p = blendpose(p, p2, herm((u - 2.64) / 0.81))
        picture(c, img, p, w, h, slot)
        if v.rect and (not j or u < 2.65):
            r = place(p, v.rect)
            if inside(r, slot):
                begin = 1.10 if j else 1.76
                atom(c, *r, u - begin, gate(u, begin, begin + 0.18), 0xFF00AD9C)
        x = slot[0]
        import choreography as motion

        ink_age = u - 2.43 if j and u >= 2.43 else u
        motion.group(c, motion.arrive(t, 0.77, 0.61), y=22)
        mat.card(c, x, 685, slot[2], 169, 24)
        words = (
            ("复制时", "先选中要复制的文字")
            if not j
            else ("粘贴示例", "把已复制的文件路径粘到光标处")
            if u < 2.43
            else ("回车示例", "按下 Enter 执行已核对的命令")
        )
        motion.words(c, tx, ink_age, words[0], x + 34, 749, 34, WATER, "Bold", length=0.23, lift=6)
        motion.words(
            c,
            tx,
            ink_age,
            words[1],
            x + 34,
            815,
            42,
            DARK,
            "Medium",
            "l",
            747,
            wait=0.045,
            length=0.21,
            lift=6,
        )
        c.restore()
    cx = mix(960, 1395, m)
    width = mix(1223, 981, m)
    keys(c, cx, mix(407, 410, m), width, events, u, hot)
    label_time = u - 2.43 if j and u >= 2.43 else u
    desc = label_time if j else (u - 4.14 if u >= 4.14 else u - 2.35 if u >= 2.35 else u)
    badge(c, cx, 686, mix(1115, 918, m), code, word, detail, label_time, detail_time=desc)
    mat.head(
        c,
        i,
        i.heading,
        "蓝色的键先按住" if len(hot) > 1 else "按一次就松开",
        "",
        "组合键" if len(hot) > 1 else "单个按键",
        t,
        0,
        fr / i.frames,
    )


# Each keyframe is relative to its real shot, so a cut into a short episode
# cannot move the press before the corresponding application.
# (chapter,index,caption,insert) -> keys, last contact, short verb, help
CONTACTS = {
    (2, 1, 0, 0): ("Win I", 1.83, "设置", "Windows 标志键在左下方"),
    (2, 5, 0, 0): ("Ctrl Shift Esc", 1.94, "打开任务管理器", "先按住 Ctrl 和 Shift，再按 Esc"),
    (2, 8, 0, 0): ("Win E", 1.89, "打开文件夹窗口", "按住 Windows 标志键，再按 E"),
    (3, 6, 0, 0): ("Ctrl J", 1.37, "下载记录", "先点一下浏览器，再按这两个键"),
    (3, 15, 0, 0): ("Win R", 1.69, "运行", "先按住 Windows 标志键，再按 R"),
    (3, 15, 1, 0): ("Enter", 0.79, "打开窗口", "输好 powershell，按回车"),
    (3, 16, 1, 0): ("Alt Tab", 1.29, "切换窗口", "按住 Alt，轻按 Tab 选文件夹"),
    (3, 17, 0, 0): ("Shift right", 2.20, "打开更多选项", "按住左边的 Shift，右击文件"),
    (3, 17, 1, 1): ("Ctrl V", 1.92, "粘贴", "先切回蓝色窗口，再粘贴文件路径"),
    (3, 18, 1, 0): ("Enter", 1.28, "运行命令", "核对无误再按，等待结果"),
    (4, 1, 0, 0): ("right", 1.39, "右击", "指向外层 ZIP，按一下右键"),
    (4, 3, 1, 0): ("double", 2.64, "双击", "指向普通文件夹，连按两下左键"),
    (4, 4, 1, 0): ("double", 4.46, "双击", "只在解压完的文件夹里运行"),
}


def contact_for(i, fr):
    from cinema import where, take_at

    if (i.ch, i.index) not in PHYSICAL:
        return
    j, u, L = where(i, fr)
    part = 1 if take_at(i, fr)[0].start else 0
    return CONTACTS.get((i.ch, i.index, j, part))


PHYSICAL = {k[:2] for k in CONTACTS}


def contact_view(pl, c, fr, info):
    from cinema import (
        take_at,
        movie,
        picture,
        camera,
        where,
        aspect,
        blendpose,
        place,
        atom,
        inside,
    )

    i = pl.i
    t = fr / 60
    v, u, n = take_at(i, fr)
    seq, hit, result, hint = info
    hands = seq.split()
    pointer = hands[-1] if hands[-1] in ("right", "left", "double") else None
    if pointer:
        hands = hands[:-1]
    tag = " + ".join(
        hands + ([dict(right="右键", double="左键", left="左键")[pointer]] if pointer else [])
    )
    mat.bed(c, i.ch, t)
    slot = SHOW if not hands else (61.0, 150.0, 837.0, 697.0)
    img = movie(pl, v, u)
    w, h = img.width(), img.height()
    goal = camera(w, h, v.rect, v.lens, slot)
    if pl.k == (3, 17) and not v.start and pointer:
        goal = blendpose(
            goal, camera(w, h, None, (107, 94, 614, 495), slot), herm((u - hit) / 0.70)
        )
    elif pl.k == (2, 1) and u > 3:
        goal = blendpose(goal, camera(w, h, None, (221, 0, 1493, 786), slot), herm((u - 3.1) / 1.4))
    pose = blendpose(
        aspect(w, h, slot),
        goal,
        (0.11 if v.wide else 0.62)
        + (0.89 if v.wide else 0.38) * herm((u - 0.1) / min(1.24, max(0.68, hit - 0.1))),
    )
    picture(c, img, pose, w, h, slot)
    if v.rect:
        r = place(pose, v.rect)
        if inside(r, slot):
            at = max(0.14, (v.appear - v.begin) / v.speed + 0.08)
            alpha0 = (
                gate(u, at, at + 0.19)
                * (1 - gate(v.time(u), v.hide - 0.09, v.hide))
                * (1 - gate(u, n - 0.28, n - 0.05))
            )
            atom(c, *r, u - at, alpha0, 0xFF009B96)
    if hands:
        span = len(hands) + bool(pointer) - 1
        events = [
            (key, max(0.18, hit - 0.52 * (span - rank)), hit + 0.27 + 0.30 * (span - rank))
            for rank, key in enumerate(hands)
        ]
        if pointer:
            keys(c, 1301, 406, 752, events, u, hands)
            mouse(c, 1777, 413, 154, pointer, u, (hit,), 0, -5)
        else:
            keys(c, 1398, 406, 937, events, u, hands)
        badge(c, 1394, 674, 918, tag, result, hint, u)
    else:
        clicks = (hit - 0.195, hit) if pointer == "double" else (hit,)
        mouse(c, 1543, 408, 285, pointer, u, clicks, 0, -3)
        badge(c, 1543, 686, 604, tag, result, hint, u)
    mat.head(c, i, i.heading, v.title, i.role, v.what, t, 0, fr / i.frames)
