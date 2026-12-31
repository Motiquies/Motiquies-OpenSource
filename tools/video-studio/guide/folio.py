"""Shared material and camera stage. No duplicate silhouettes behind the working screen."""

from pen import *
import cv2
from cut import F


def pair(color, base=white, w=0.85):
    return rgb(color, base, w)


sea = 0xFF007D82
deep = 0xFF152438
slate = 0xFF466273
green = 0xFF00796B
orange = 0xFFAE5721
pencil = 0xFF677586
accents = (
    sea,
    0xFF067982,
    0xFF224F99,
    0xFF19699A,
    0xFF0C745E,
    0xFF7D4F9A,
    0xFF166793,
    0xFF216B70,
    0xFF20688A,
    0xFF83502C,
    0xFF175C8B,
    0xFF146957,
    0xFF925034,
    0xFF375A91,
)
washes = (
    "d4f2f5",
    "a4e3e5",
    "b4cbfa",
    "abe4fa",
    "c2eadb",
    "dfc8eb",
    "b6dcfa",
    "a4e5e5",
    "a9dfef",
    "f3d2b2",
    "b4d7fc",
    "b7e6d6",
    "fbd3bf",
    "bcd9ff",
)


def bgcol(ch):
    return int(washes[ch % len(washes)], 16) | 0xFF000000


@lru_cache(9)
def substrate(ch):
    # Slightly defocused in-world plate. The only monitor you see is the one being used.
    filename = (
        "path",
        "inlet",
        "coast-44",
        "coast-53",
        "coast-40",
        "coast-13",
        "coast-116",
        "path",
        "coast-53",
        "inlet",
        "coast-40",
        "coast-116",
        "coast-44",
        "coast-13",
    )[ch]
    vid = cv2.VideoCapture(str(ROOT / ("footage/" + filename + ".mp4")))
    vid.set(1, min(int(vid.get(7)) // 3, 38))
    ok, m = vid.read()
    vid.release()
    assert ok, filename
    a = cv2.resize(m, (320, 180), interpolation=cv2.INTER_AREA)
    a = cv2.GaussianBlur(a, (0, 0), 3.0)
    img = sk.Image.fromarray(
        cv2.cvtColor(a, cv2.COLOR_BGR2BGRA),
        colorType=sk.ColorType.kBGRA_8888_ColorType,
        alphaType=sk.AlphaType.kPremul_AlphaType,
    )
    b, s, c = surface()
    c.clear(white)
    col = bgcol(ch)
    tone = accents[ch]
    c.drawRect(
        R(0, 0, W, H),
        grad(
            180,
            0,
            1660,
            1090,
            pair(col, white, 0.19),
            pair(col, white, 0.65),
            pair(col, white, 0.23),
        ),
    )
    pic(c, img, 0, 0, W, H, 0.124)
    c.drawRect(
        R(0, 0, W, H),
        grad(0, 0, 1520, 1080, alpha(col, 0.26), alpha(white, 0.024), alpha(tone, 0.052)),
    )
    # Contour lines along the outside edges of the photograph, away from text.
    for j in range(4):
        dy = j * 22
        curve(
            c,
            [
                (-40, 653 + dy),
                (179, 638 + dy, 222, 312 + dy, 348, 252 + dy),
                (518, 167 + dy, 662, 302 + dy, 914, 254 + dy),
                (1580, 128 + dy, 1523, 854 + dy, 1980, 768 + dy),
            ],
            alpha(white, 0.33 - 0.038 * j),
            2.05 + j * 0.12,
        )
    return s.makeImageSnapshot()


def bed(c, ch, t=0):
    pic(c, substrate(ch), 0, 0, W, H)
    if 0 < t < 3.6:
        q = gate(t, 0.01, 2.58)
        r = gate(t, 0.64, 3.6)
        curve(
            c,
            [
                (-40, 653),
                (179, 638, 222, 312, 348, 252),
                (518, 167, 662, 302, 914, 254),
                (1580, 128, 1523, 854, 1980, 768),
            ],
            alpha(white, 0.85),
            3.2,
            q,
            r,
        )


@lru_cache(45)
def shadow_tile(radius):
    # Compute a short contact shadow and the large penumbra just once.
    n = 180
    yy, xx = np.indices((n, n), dtype=np.float32)
    a = np.maximum(abs(xx - 89.5) - (55 - radius), 0)
    b = np.maximum(abs(yy - 89.5) - (55 - radius), 0)
    mask = np.clip(radius + 0.5 - np.sqrt(a * a + b * b), 0, 1)
    blur = (
        cv2.GaussianBlur(mask, (0, 0), 10.2) * 0.125 + cv2.GaussianBlur(mask, (0, 0), 2.25) * 0.093
    )
    px = np.clip(blur[:, :, None] * np.array([83, 60, 23, 255], np.float32) + 0.5, 0, 255).astype(
        np.uint8
    )
    return sk.Image.fromarray(
        px,
        colorType=sk.ColorType.kBGRA_8888_ColorType,
        alphaType=sk.AlphaType.kPremul_AlphaType,
        copy=True,
    )


def drop(c, x, y, w, h, r, op=1):
    if op <= 0:
        return
    r = max(2, min(48, round(r), int(min(w, h) / 2)))
    img = shadow_tile(r)
    # Pad by 35 native pixels. The card hides the centre when opaque.
    cap = min(43, r + 12, h * 0.5, w * 0.5)
    cut = (0, 35 + cap, 145 - cap, 180)
    edges = (x - 35, x + cap, x + w - cap, x + w + 35)
    rows = (y - 30, y + cap + 5, y + h - cap + 5, y + h + 40)
    for i in range(3):
        for j in range(3):
            if i == j == 1:
                continue
            if not (edges[i + 1] > edges[i] and rows[j + 1] > rows[j]):
                continue
            pic(
                c,
                img,
                edges[i],
                rows[j],
                edges[i + 1] - edges[i],
                rows[j + 1] - rows[j],
                min(1, op),
                (cut[i], cut[j], cut[i + 1] - cut[i], cut[j + 1] - cut[j]),
            )


def card(c, x, y, w, h, r=24, fill=white, op=1, shadow=1, edge=None):
    if op < 0.001:
        return
    if shadow:
        drop(c, x, y, w, h, r, op * shadow)
    box(c, x, y, w, h, r, alpha(fill, op), alpha(edge, op) if edge else None, 1.1)


def rule(c, x, y, length, col, anim=1, thick=6):
    if length > 0 and anim > 0:
        box(c, x, y, length * sat(anim), thick, thick * 0.5, col)


def caption_card(c, words, dark=False, layer=-1):
    w0 = max(measure(z, 45, "Medium") for z in words)
    w = min(1812, max(814, w0 + 148))
    x = (1920 - w) * 0.5
    h = 150 if len(words) == 2 else 113
    y = 194 - h
    col = 0xFFFDFEFE if not dark else 0xFF11293F
    ink0 = deep if not dark else white
    if layer in (-1, 0):
        card(c, x, y, w, h, 25, col, shadow=1.36)
    if layer in (-1, 1):
        box(c, x + 23, y + 21, 7, h - 42, 3.5, sea if not dark else 0xFF6BE2D8)
    for j, z in enumerate(words):
        if layer not in (-1, j + 2):
            continue
        cy = y + h * 0.5 + (j - (len(words) - 1) * 0.5) * 57.8
        centered(c, z, 970, cy, 45, ink0, "Medium", w - 102)


SHOW_NO = None


def head(c, i, one, two="", kind="", mode="", t=3, at=0, scroll=1):
    from choreography import arrive, glide, strip, local

    args = (i.ch, i.topic, one, two, kind, mode)
    start = t - at
    # On a cue change only the short hint animates. Never bounce the
    # episode number or replay the entire page just because a label changed.
    current = local(t, i.local) if two and len(getattr(i, "keys", [])) > 1 else start
    if start >= 0.53 and current >= 0.19:
        strip(c, header_image(*args, -1, SHOW_NO), 0, 0, 1)
    else:
        for j, (delay, duration, lift, slide) in enumerate(
            (
                (0, 0.31, -11, 0),
                (0.025, 0.30, -10, -11),
                (0.055, 0.33, -8, -8),
                (0.10, 0.32, 8, 9),
                (0.12, 0.36, 0, 18),
            )
        ):
            a = arrive(start + 1 / 60, delay, duration)
            if j == 3 and start > current:
                a = arrive(current + 1 / 60, 0, 0.18)
            if a:
                strip(c, header_image(*args, j, SHOW_NO), 0, lift * (1 - a), a, slide * (1 - a))
    s = sat(scroll)
    rule(c, 83, 107, 1753, accents[i.ch], 0.66 * s + 0.34 * glide(s), 4.5)


@lru_cache(32)
def header_image(ch, topic, one, two, kind, mode, layer=-1, number=None):
    b, canvas, c = surface(1920, 134)
    c.clear(0)
    theme = accents[ch]
    if layer in (-1, 0):
        card(c, 56, 24, 1808, 88, 23, white, shadow=0.86)
    if layer in (-1, 1):
        sn = "%02d" % ch if number is None else number
        tx(c, sn, 88, 85, 45, theme, "Bold", "l", 68)
        line(c, (169, 47), (169, 89), 0xFFD2DFE4, 1.6)
        tx(c, topic, 194, 82, 37, slate, "Medium", "l", 348)
    x = max(424, 194 + min(348, measure(topic, 37, "Medium")) + 47)
    if kind and kind not in one:
        k = kind + "   "
        ink1 = orange if kind in ("注意", "已过期") else theme
        # Keep exactly the measured width on every transparent slice.
        x += tx(c, k, x, 83, 36, ink1 if layer in (-1, 2) else 0, "Bold", "l", 190)
    limit = 1596 - x
    w = min(measure(one, 43, "Bold"), limit if not two else min(583, limit * 0.55))
    if layer in (-1, 2):
        tx(c, one, x, 84, 43, deep, "Bold", "l", w)
    if layer in (-1, 3) and two and two != one:
        m = x + w + 28
        if m < 1580:
            tx(c, two, m, 82, 33, theme, "Medium", "l", 1595 - m)
    if layer in (-1, 4) and mode:
        a = orange if mode in ("暂停核对", "对照一下") else theme
        box(c, 1623, 42, 213, 53, 16, pair(a, white, 0.90))
        centered(c, mode, 1729, 68, 31, a, "Medium", 193)
    return canvas.makeImageSnapshot()


def iconless_index(c, pl, t):
    from caption import hand

    i = pl.i
    ch = i.ch
    bed(c, ch, t)
    lg = gate(t, 0.02, 1.02)
    hand(c, "这趟旅程", 85, 125, 77, (t + 0.22) / 0.96, 570, deep, "l", 1, "Bold")
    hand(c, "安装与进服指南", 472, 121, 49, (t - 0.25) / 0.88, 584, sea)
    tx(c, "Motiquies   /   3.5.0", 1822, 120, 39, slate, "Medium", "r", 490, lg)
    rule(c, 87, 157, 1744, alpha(white, 0.83), gate(t, 0.11, 1.09), 4)
    for col, nums in enumerate((range(1, 8), range(8, 14))):
        x = 83 + 887 * col
        y = 196 + 41 * (1 - out((t - 0.22 * col) / 0.78))
        q = gate(t, 0.05 + col * 0.19, 0.61 + col * 0.19)
        card(c, x, y, 858, 668, 29, white, q)
        for j, k in enumerate(nums):
            a = gate(t, 0.29 + 0.072 * k, 0.64 + 0.072 * k)
            if a <= 0:
                continue
            x0 = x + 34 + 12 * (1 - a)
            y0 = y + 62 + j * 91
            title = pl.groups[k][0].heading
            if k == 4:
                title = "电脑新手 · PCL2 便携版"
            if k == 5:
                title = "已有启动器 · 导入 ZIP"
            b, e = [
                (0, 0),
                (1.45, 4.51),
                (7.37, 9.28),
                (8.68, 10.01),
                (9.62, 11.64),
                (11.14, 13.43),
                (12.94, 15.05),
                (14.89, 16.78),
                (15.86, 17.88),
                (16.74, 17.97),
                (16.99, 18.1),
                (17.8, 19.38),
                (18.93, 21.56),
                (19.92, 21.95),
            ][k]
            hot = gate(t, b, b + 0.47) * (1 - gate(t, e - 0.55, e))
            shade0 = accents[k]
            if hot > 0.001:
                box(c, x + 16, y0 - 40, 825, 80, 17, alpha(bgcol(k), hot * 0.62))
            tx(c, pl.marks[k], x0, y0 + 15, 43, shade0, "Bold", "l", 174, a)
            tx(c, "%02d" % k, x0 + 168, y0 + 12, 31, slate, "Medium", "l", 62, a)
            tx(c, title, x0 + 241, y0 + 15, 43, deep, "Medium", "l", 530, a)
            if j != len(nums) - 1:
                line(c, (x + 29, y0 + 45), (x + 828, y0 + 45), alpha(0xFFE6EDEF, a), 1)
            if hot:
                rule(c, x0, y0 + 28, 113, alpha(shade0, hot), gate(t, b, b + 0.5), 5)
    if t > 0.9:
        rule(c, 1005, 756, 783, 0xFFE5EBEF, gate(t, 0.9, 1.42), 2)
        centered(
            c,
            "拖动播放进度条，跳到对应时间",
            1400,
            806,
            34,
            sea,
            "Medium",
            760,
            gate(t, 1.12, 1.75),
        )
