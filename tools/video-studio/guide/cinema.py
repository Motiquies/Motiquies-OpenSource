"""One lens per real host screen. All coordinates are input pixel coordinates.
Subtitles own a separate band. No mouse is drawn over live capture.
"""

from live import *
from takes import PAGES
import folio as mat
from bisect import bisect_right
from typing import NamedTuple

S = (63.0, 136.0, 1794.0, 737.0)
SHA = "5EEA8BBE6C4153FF34B795F984023EF7BFD23AFCB83C3BFF0F2941C4BF034CD6"


def where(i, fr):
    j = max(0, min(len(i.local) - 2, bisect_right(i.local, fr) - 1))
    return j, (fr - i.local[j]) / 60, i.durs[j] / 60


def aspect(w, h, slot=S):
    x, y, r, b = slot
    fac = min(r / w, b / h)
    return fac, x + (r - fac * w) * 0.5, y + (b - fac * h) * 0.5


def camera(w, h, target=None, region=None, slot=S, cap=3.5):
    # Source-to-film transform. Respect the source edges when the target lies in a corner.
    a, x, y = aspect(w, h, slot)
    u, v, sw, sh = slot
    if not region and not target:
        return (a, x, y)
    if region:
        rx, ry, rw, rh = region
        cx, cy = pin(region)
        fit = min(sw * 0.986 / rw, sh * 0.988 / rh)
    else:
        rx, ry, rw, rh = target
        cx, cy = pin(target)
        fit = min(
            sw / (rw + max(176, rw * 0.22)),
            sh / (rh + max(100, rh * 0.24)),
            sw / max(383, 0.47 * min(w, 1860)),
            sh / max(158, 0.42 * min(h, 1150)),
        )
    if target:
        fit = min(fit, (sw - 29) / target[2], (sh - 23) / target[3])
    sc = max(a, min(fit, cap))

    def axis(o, length, zone, anchor, nt, idx):
        if length * sc <= zone + 0.001:
            return o + (zone - length * sc) * 0.5
        l, r = o + zone - length * sc, o
        if nt:
            lo = o + 12 - nt[idx] * sc
            hi = o + zone - 12 - (nt[idx] + nt[idx + 2]) * sc
            if min(hi, r) >= max(lo, l):
                l, r = max(l, lo), min(r, hi)
        return keep(o + zone * 0.5 - sc * anchor, l, r)

    return sc, axis(u, w, sw, cx, target, 0), axis(v, h, sh, cy, target, 1)


def visible(p, w, h, slot=S):
    s0, x, y = p
    u, v, a, b = slot
    l = max(x, u)
    top = max(y, v)
    return l, top, min(x + s0 * w, u + a) - l, min(y + s0 * h, v + b) - top


def picture(c, img, p, w, h, slot=S, extra=None):
    x, y, ww, hh = visible(p, w, h, slot)
    rw = min(19, max(6, 0.021 * hh))
    s0, ox, oy = p
    mat.card(c, x - 4, y - 4, ww + 8, hh + 8, rw + 4, white, shadow=1.18)
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(x, y, ww, hh), rw, rw), True)
    pic(c, img, ox, oy, w * s0, h * s0)
    if extra:
        extra()
    c.restore()


def inside(r, slot=S, m=1.2):
    x, y, w, h = r
    u, v, a, b = slot
    return x >= u - m and y >= v - m and x + w <= u + a + m and y + h <= v + b + m


def take_at(i, fr):
    sub, tt, dur = where(i, fr)
    seq = PAGES[(i.ch, i.index)][sub]
    idx = max(0, bisect_right([s.start * dur for s in seq], tt) - 1)
    start = seq[idx].start * dur
    L = (seq[idx + 1].start * dur if idx + 1 < len(seq) else dur) - start
    return seq[idx], tt - start, L


def movie(pl, take, age):
    if take.name.endswith(".mp4"):
        v = pl.vid(take.name)
        a = take.time(age)
        im = v(a * v.fps)
        # The file name and destination remain visible. A browser-signed URL must
        # never reach the audience, including the first/last animated dialog frame.
        if (take.name.endswith("/rlabzipcn.mp4") and a >= 9.25) or (
            take.name.endswith("/rlabsavepkg.mp4") and a <= 4.80
        ):
            buf = sk.Surface(im.width(), im.height())
            cc = buf.getCanvas()
            cc.drawImage(im, 0, 0)
            cc.drawRect(sk.Rect.MakeXYWH(780, 435, 414, 39), sk.Paint(Color=0xFFD4DEE6))
            return buf.makeImageSnapshot()
        return im
    im = loadpic(take.name)
    if take.name.endswith("/MC-demo/screenshots/preload.png"):
        return safe_map(take.name)
    return im


@__import__("functools").lru_cache(1)
def safe_map(name):
    im = loadpic(name)
    assert im.width() == 1920 and im.height() == 1080
    buf = sk.Surface(1920, 1080)
    cc = buf.getCanvas()
    cc.drawImage(im, 0, 0)
    cc.drawRect(sk.Rect.MakeXYWH(898, 480, 326, 61), sk.Paint(Color=0xFFB5D0D4))
    return buf.makeImageSnapshot()


def projected(pl, fr, scene):
    # A fresh screen first shows where the window sits. If the same clip continues,
    # pan directly from the preceding detail instead of resetting on a subtitle.
    i = pl.i
    w, h = scene.width(), scene.height()
    v, age, span = take_at(i, fr)
    P = pl.k in ((3, 19), (3, 20))
    box0 = (
        (63.0, 136.0, 1794.0, 547.0)
        if P
        else (63.0, 136.0, 1794.0, 567.0)
        if pl.k in HOWKEYS
        else S
    )
    before = aspect(w, h, box0)
    end = camera(w, h, v.rect, v.lens, box0)
    prev = int(round(fr - age * 60)) - 1
    other = take_at(i, prev)[0] if prev >= 0 else None
    if other is None:
        a = pl.prev
        if (a.ch, a.index) in PAGES:
            other = take_at(a, a.frames - 1)[0]
    continuation = other and other.name == v.name and abs(other.end - v.begin) < 2
    if continuation and not v.wide:
        before = camera(w, h, other.rect, other.lens, box0)
    elif not v.wide:
        # Keep enough context at the cut, with no gratuitous snap back to the desktop.
        before = blendpose(before, end, 0.27 if span > 3.6 else 0.63)
    settle = min(1.63, max(0.58, span * 0.41)) if v.wide else min(1.09, max(0.47, span * 0.32))
    start = 0.38 if v.wide else 0.07
    if v.hide < 999:
        settle = min(settle, max(0.35, (v.hide - v.begin) / v.speed - 0.3))
    pose = blendpose(before, end, herm((age - start) / settle))
    now = v.time(age)
    when = max((v.appear - v.begin) / v.speed + 0.052, min(0.32, start + 0.09))
    op = gate(age, when, when + 0.25) * (1 - gate(age, span - 0.29, span - 0.025))
    if v.hide < 999:
        op *= 1 - gate(now, v.hide - 0.12, v.hide)
    return pose, box0, op, age - when


import choreography as _motion


def proof_card(c, k, age):
    # Two half-lines make the whole digest readable even on a mobile player.
    _motion.group(c, _motion.arrive(age, 0, 0.37), y=14)
    mat.card(c, 187, 708, 1546, 157, 23, white)
    tx(c, "3.5.0   /   PCL2 便携版", 220, 759, 34, mat.deep, "Bold", "l", 471)
    tx(c, "SHA-256   ·   64 位", 220, 816, 28, mat.slate, "Medium")
    line(c, (660, 734), (660, 841), 0xFFDBE9EF, 2)
    for r in range(2):
        for n in range(4):
            base = r * 32 + n * 8
            tx(
                c,
                SHA[base : base + 8],
                704 + 253 * n,
                769 + 57 * r,
                37,
                mat.sea if n % 2 == 0 else mat.deep,
                "Bold",
                "l",
                218,
                _motion.arrive(age, 0.024 * (4 * r + n), 0.27),
            )
            q = _motion.action(age, 0.25 + 0.45 * (4 * r + n), 0.71 + 0.45 * (4 * r + n))
            mat.rule(c, 704 + 253 * n, 779 + 57 * r, 188, alpha(mat.sea, 0.6), q, 3.5)
    c.restore()


def take_scene(pl, c, fr):
    i = pl.i
    t = fr / 60
    v, age, L = take_at(i, fr)
    scene = movie(pl, v, age)
    p, slot, op, a = projected(pl, fr, scene)
    mat.bed(c, i.ch, t)
    picture(c, scene, p, scene.width(), scene.height(), slot)
    if v.rect and op > 0:
        r = place(p, v.rect)
        if inside(r, slot):
            atom(c, *r, a, op, 0xFF00A299)
    if pl.k in ((3, 19), (3, 20)):
        if pl.k == (3, 19) and fr < i.local[1] and v.time(age) < 21.95:
            _motion.group(c, _motion.arrive(t, 0, 0.36), y=13)
            mat.card(c, 496, 738, 928, 100, 24, white)
            centered(
                c,
                "等到 Hash 下方出现一长串数字和字母",
                960,
                787,
                40,
                mat.deep,
                op=_motion.arrive(t, 0.08, 0.32),
            )
            c.restore()
        else:
            proof_card(c, pl.k, t if pl.k == (3, 20) else max(0, t - 4.52))
    if pl.k in HOWKEYS:
        j, st, _ = where(i, fr)
        hotbar(c, pl.k, j, st)
    a = v.what
    if mat.SHOW_NO is not None and i.ch == 1 and i.index in (5, 6, 7, 8):
        a = {5: "第 02 集", 6: "第 03 至 05 集", 7: "第 06 集", 8: "第 10 集"}[i.index]
    if (
        v.name.endswith(".mp4")
        and L > 2.9
        and v.end - v.begin > 1.7
        and age > (v.end - v.begin) / v.speed + 0.33
        and L - age > 0.09
    ):
        a = (
            "停下来核对"
            if a in ("核对版本", "已定位", "暂停核对", "检查拼写", "看文件名", "阅读后返回", "等待")
            else "画面暂停"
        )
    mat.head(c, i, i.heading, v.title, i.role, a, t, 0, t * 60 / i.frames)


# Keep the emulator performance strip and the baked-in 3 px shadowed
# title/footer clear of the viewer. These are viewports in the ORIGINAL
# 1600 x 900 recordings, not retouched labels or replacement UI.
MOBILE_VIEWS = {
    (10, 12): (
        (14, 107, 1572, 643),
        (241, 103, 1350, 554),
        (277, 104, 1316, 550),
        (229, 103, 1363, 557),
    ),
    (10, 13): (
        (51, 119, 1498, 622),
        (140, 152, 1320, 499),
        (180, 204, 1240, 506),
        (679, 319, 799, 342),
    ),
}


def mobile_view(f, index, slot):
    if f.key not in MOBILE_VIEWS:
        return None
    assert (f.width, f.height) == (1600, 900), "Recheck Android capture dimensions"
    views = MOBILE_VIEWS[f.key]
    assert len(views) == 1 + len(f.focus)
    if index is None:
        return camera(f.width, f.height, None, views[0], slot)
    return camera(f.width, f.height, f.focus[index], views[1:][index], slot)


def startpose(f, slot=S):
    if f.key in MOBILE_VIEWS:
        return mobile_view(f, None, slot)
    w, h = f.width, f.height
    # Long browser pages can never be shown whole at a useful scale.
    if f.site or h > 1.26 * w:
        return camera(w, h, None, f.src, slot)
    return aspect(w, h, slot)


def endpose(f, k, slot=S):
    if f.key in MOBILE_VIEWS:
        return mobile_view(f, k, slot)
    w, h = f.width, f.height
    if not f.marks:
        return camera(w, h, None, f.src, slot)
    r = f.focus[k]
    cx, cy = pin(r)
    # Reframe small controls in the context of nearby labels.
    factor = 1.12 if f.phone else 1
    ww = max(459, min(w, 783) * 0.8, r[2] + max(177, 0.29 * r[2])) * factor
    hh = max(229, min(h, 700) * 0.45, r[3] + max(100, 0.28 * r[3])) * factor
    if w > 1700 and not f.desk and not f.win and not f.site:
        ww = max(884, ww)
        hh = max(386, hh)
    if f.site:
        ww = max(1257, ww)
        hh = max(630, hh)
    if f.key == (3, 24):
        reg = [(442, 171, 617, 378), (500, 343, 898, 420), (547, 418, 886, 381)][k]
        return camera(w, h, r, reg, slot)
    if f.phone and h > w:
        ww = min(ww, w)
        hh = min(h, hh * 1.68)
    # Ink remains sharpest below 3.35x linear source enlargement.
    reg = (cx - ww * 0.5, cy - hh * 0.5, ww, hh)
    return camera(w, h, r, reg, slot, 3.35)


def static_params(pl, fr, f=None, slot=S):
    f = f or pl.f
    t = fr / 60
    k = min(len(f.ticks) - 2, bisect_right(f.ticks, t) - 1)
    age = t - f.ticks[k]
    left = f.ticks[k + 1] - t
    span = age + left
    if k:
        before = endpose(f, k - 1, slot)
    elif getattr(pl, "bp", None) and pl.bp.file == f.file and pl.bp.key not in PAGES and not f.site:
        before = endpose(pl.bp, -1, slot)
    else:
        before = startpose(f, slot)
    # First get one's bearings, then land beside the exact control to activate.
    delay = 0.17 if k else min(0.83, span * 0.135)
    move = min(1.67 if k == 0 else 1.18, max(0.6, span * 0.33))
    u = herm((age - delay) / move)
    p = blendpose(before, endpose(f, k, slot), u)
    begin = delay + move * 0.44
    op = gate(age, begin, begin + 0.29) * (1 - gate(left, 0.37, 0.061))
    return k, p, age, left, op, age - begin


def static_scene(pl, c, fr):
    i = pl.i
    f = pl.f
    t = fr / 60
    L = i.frames / 60
    j, st, l = where(i, fr)
    k, p, age, left, op, a = static_params(pl, fr)
    mat.bed(c, i.ch, t)
    picture(c, loadpic(f.file), p, f.width, f.height, S, lambda: room_action(c, f, p, t))
    if not f.marks:
        mat.head(c, i, i.heading, i.keys[min(j, len(i.keys) - 1)], i.role, "游戏实拍", t, 0, t / L)
        return
    r = place(p, f.focus[k])
    m = f.marks[k]
    verb = m.action
    if op > 0.001 and inside(r):
        atom(c, *r, a, op, 0xFF009F9A if not f.dark else 0xFF00AEAE)
        if verb not in ("read", "point"):
            touch = f.phone or i.style in ("and", "tab")
            t0 = max(0.25, min(1.64, (age + left) * 0.244))
            tm = age - t0
            step = herm(tm / 0.83)
            target = point(f, p, k)
            x, y = pointer_move(
                (
                    target[0] + (105 if target[0] < 1040 else -126),
                    target[1] + (81 if target[1] < 565 else -99),
                ),
                target,
                step,
            )
            ring = (tm - 0.81) / 0.74
            opacity = (
                op
                * gate(tm, 0.54 if touch else 0.14, 0.74 if touch else 0.45)
                * (1 - gate(tm, 1.42, 2.03))
            )
            if verb == "double" and tm > 1.15:
                ring = (tm - 1.15) / 0.74
            if inside((x - 6, y - 6, 35, 39), S, 25):
                guide_cursor(c, x, y, max(0, ring), touch, 1.07, opacity)
    info, extra = subcue(i, k, t, len(f.marks))
    if len(f.marks) == 1 and len(i.keys) > 1 and j > 0:
        info = i.keys[min(j, len(i.keys) - 1)]
    mode = {
        "drag": "拖动",
        "up": "向上滑动",
        "right": "右击",
        "double": "双击",
        "click": "轻触" if f.phone else "单击",
        "read": "看这里",
        "point": "对照一下",
    }.get(verb, "")
    if extra and info == i.heading:
        info = extra
    mat.head(c, i, i.heading, info, i.role, mode, t, 0, t / L)


def route(pl, c, fr):
    from director import last_land, deskline

    i = pl.i
    k = pl.k
    t = fr / 60
    if getattr(i, "fn", "") == "extension" or k == (4, 20):
        from interlude import extra

        return extra(pl, c, fr)
    if k in ((1, 9), (1, 10)):
        from controls import teach_mouse, teach_keys

        return (teach_mouse if k[1] == 9 else teach_keys)(pl, c, fr)
    if k == (6, 16):
        from fieldnotes import renderer_scroll

        return renderer_scroll(pl, c, fr)
    if k in PAGES:
        import continuity

        if k in continuity.GO:
            return continuity.draw(pl, c, fr)
        from controls import contact_for, contact_view

        contact = contact_for(i, fr)
        if contact:
            return contact_view(pl, c, fr, contact)
        return take_scene(pl, c, fr)
    if k == (1, 0):
        return deskline(c, t, pl.marks, pl.vid("footage/coast-13.mp4"))
    if k == (1, 1):
        return mat.iconless_index(c, pl, t)
    if i.kind == "end":
        return last_land(pl, c, fr)
    if k == (13, 15):
        from sequences import story

        return story(pl, c, fr)
    if i.file:
        return static_scene(pl, c, fr)
    if i.kind == "ch":
        return new_chapter(pl, c, fr)
    if k in ((8, 3), (8, 4), (8, 11), (8, 13)):
        from conversations import explain

        return explain(pl, c, fr)
    if i.fn == "community":
        from conversations import exchange

        return exchange(pl, c, fr)
    from sequences import story

    return story(pl, c, fr)


HOWKEYS = {
    (1, 10): [
        [("Win + R", "打开「运行」")],
        [("Ctrl + C", "复制"), ("Ctrl + V", "粘贴"), ("Enter", "回车")],
    ],
    (2, 5): [
        [("Ctrl + Shift + Esc", "打开任务管理器")],
        [("详细信息", "展开"), ("性能", "点上方标签"), ("GPU", "左侧找型号")],
    ],
    (3, 11): [
        [("打开文件", "先核对文件名"), ("发布者", "核对身份")],
        [("先核对", "来源、路径和校验值"), ("仅此提示", "确认后点「运行」")],
    ],
    (3, 15): [
        [("Win + R", "打开「运行」"), ("powershell", "输入英文")],
        [("Enter", "按一下回车，等待打开")],
    ],
    (3, 16): [
        [("Get-FileHash -Algorithm SHA256 -LiteralPath", "")],
        [("空格", "最后留一格"), ("Alt + Tab", "切换窗口")],
    ],
    (3, 17): [
        [("Shift", "按住这一个键，再用鼠标右击文件")],
        [("Alt + Tab", "切回蓝色窗口"), ("Ctrl + V", "粘贴")],
    ],
    (3, 18): [[('"   "', "路径两边各有一个英文双引号")], [("Enter", "运行上面的命令")]],
}


def hotbar(c, k, j, age):
    entries = HOWKEYS[k][j]
    widths = [
        measure(key, 42, "Bold") + 70 + (measure(value, 34, "Medium") + 32 if value else 0)
        for key, value in entries
    ]
    w = max(565, sum(widths) + 124 + 88 * (len(widths) - 1))
    x0 = 960 - w * 0.5
    rail = _motion.arrive(age, 0, 0.32)
    y = 796 + 14 * (1 - rail)
    mat.card(c, x0, y - 64, w, 128, 24, white, rail)
    x = 960 - (sum(widths) + 88 * (len(widths) - 1)) * 0.5
    for h, ((key, word), width) in enumerate(zip(entries, widths)):
        kw = measure(key, 42, "Bold") + 70
        q = _motion.arrive(age, 0.16 + h * 0.41, 0.41)
        dy = 3 * (
            gate(age, 0.95 + h * 0.6, 1.04 + h * 0.6) - gate(age, 1.14 + h * 0.6, 1.35 + h * 0.6)
        )
        mat.card(c, x, y - 37, kw, 80, 17, mat.pair(mat.sea, white, 0.65), q, 0)
        mat.card(c, x, y - 40 + dy, kw, 76, 17, mat.pair(mat.sea, white, 0.90), q, 0)
        centered(c, key, x + kw * 0.5, y - 3 + dy, 42, mat.sea, "Bold", kw - 40, q)
        if word:
            tx(c, word, x + kw + 28, y + 12, 34, mat.deep, "Medium", "l", width - kw - 25, q)
        x += width + 88


SCENIC = {
    2: ("coast-44", 0),
    3: ("inlet", 0),
    4: ("path", 0),
    5: ("coast-39", 0),
    6: ("coast-13", 0),
    7: ("coast-116", 0),
    8: ("coast-53", 0),
    9: ("coast-5", 0),
    10: ("coast-40", 0),
    11: ("coast-117", 0),
    12: ("coast-5", 11.2),
    13: ("inlet", 1.03),
}


def new_chapter(pl, c, fr):
    from studiofilm import of, leg

    i = pl.i
    t = fr / 60
    L = i.frames / 60
    ch = i.ch
    name, a = SCENIC[ch]
    v = pl.vid("footage/" + name + ".mp4")
    raw = v((a + t * min(1, (v.n - 2 - v.fps * a) / (v.fps * L))) * v.fps)
    zoom = 1 + 0.026 * herm(t / L)
    of(c, raw, -960 * (zoom - 1), -540 * (zoom - 1), 1920 * zoom, 1080 * zoom)
    peak = _motion.action(t, 0.30, 0.97)
    theme = mat.accents[ch]
    h = 354 if ch != 5 else 544
    x = 105.0 - 39 * (1 - out((t - 0.25) / 1.0))
    y = 492 - h * 0.52 + 33 * (1 - peak)
    w = 855
    q = peak
    mat.card(c, x, y, w, h, 34, white, q, 1.4)
    m = x + 53
    tx(c, "MOTIQUIES", m, y + 77, 35, theme, "Bold", "l", 350, q)
    tx(c, "第  %02d  章" % ch, x + w - 53, y + 78, 39, mat.slate, "Medium", "r", 250, q)
    line(c, (m, y + 108), (x + w - 52, y + 108), alpha(0xFFDCE9EB, q), 2.6, gate(t, 0.44, 1.32))
    mat.rule(c, m, y + 105, 115, theme, gate(t, 0.51, 1.32), 6)
    hand(c, i.heading, m, y + 222, 89, (t - 0.73) / 1.13, w - 106, mat.deep, "l", q, "Bold")
    tx(
        c,
        i.keys[0],
        m,
        y + 298 + 11 * (1 - gate(t, 1.16, 1.97)),
        43,
        theme,
        "Medium",
        "l",
        w - 106,
        gate(t, 1.16, 1.97),
    )
    if ch == 5:
        for j, (n, label) in enumerate([(2, "PCL2"), (4, "HMCL"), (11, "Prism")]):
            u = _motion.arrive(t, 1.63 + j * 0.21, 0.68)
            r = m + j * 257
            box(c, r, y + 347 + 23 * (1 - u), 229, 148, 22, alpha(mat.pair(theme, white, 0.916), u))
            centered(c, label, r + 114.5, y + 394 + 23 * (1 - u), 34, mat.deep, "Medium", 207, u)
            centered(c, pl.when(n), r + 114.5, y + 452 + 23 * (1 - u), 47, theme, "Bold", 207, u)
    path0 = [
        (x + w - 3, y + h - 69),
        (x + w + 127, y + h - 69, 1095, 721, 1365, 738),
        (1663, 756, 1587, 480, 1984, 470),
    ]
    leg(c, path0, t, 2.21, alpha(white, 0.94), 8.1, 1.37, 0.74)
    leg(c, path0, t, 2.16, alpha(mat.bgcol(ch), 0.87), 4.2, 1.58, 0.65)
    return True
