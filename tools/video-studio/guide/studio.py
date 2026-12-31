"""Line-drawn stage props in local coordinates. Designed for both intro and instructions."""

from pen import *


def stage(c, t, g, op=1):
    # Full-width moving drafting guides on different depth planes
    shade(c, 4, 912, 850, 245, 0.064 * op)
    shade(c, 1904, 222, 573, 367, 0.058 * op)
    for j in range(3):
        z = j * 14
        d = 19 * sin(0.31 * t + j * 0.24)
        ty = 959 + z * 0.53
        curve(
            c,
            [
                (-32, 670 + z + d),
                (250, 882 + d, 365, ty - 30, 733, ty - 46),
                (1341, ty - 74, 1620, 842 + d, 1975, 739 + z + d),
            ],
            alpha(cobalt, (0.099 - j * 0.018) * op),
            1.65 - 0.23 * j,
            gate(g, j * 0.09, 0.75 + j * 0.09),
        )
        curve(
            c,
            [(1024 + z, -42), (1351, -9 + z + d, 1637, 158 + z + d, 1950, 324 + z)],
            alpha(mid, (0.12 - j * 0.021) * op),
            1.62,
            gate(g, j * 0.07, 0.61 + j * 0.1),
        )


def route(c, x, y, x2, y2, t, q, channel=blue):
    k = (x + x2) * 0.5
    ps = [(x, y), (k, y, k, y2, x2, y2)]
    curve(c, ps, alpha(mid, 0.78), 2.4, q, dash=(8, 10))
    a = sk.PathMeasure(path(ps), False)
    for ii in range(3):
        v = (t * 0.39 + 0.33 * ii) % 1
        if v < q:
            pt = a.getPosTan(a.getLength() * v)[0]
            dot(c, pt.x(), pt.y(), 6, channel, None, 0, gate(v, 0.01, 0.2) * (1 - gate(v, 0.8, 1)))


def computer(c, t, v, label="", m=0):
    e = gate(v, 0.05, 0.96)
    b = gate(v, 0.29, 1)
    shade(c, 0, 177, 240, 25, 0.19 * e)
    form(c, [(-47, 91), (47, 91), (56, 161), (96, 171), (-96, 171), (-56, 161)], ice, blue, 3, e)
    line(c, (-94, 164), (94, 164), mid, 1.5, b)
    box(c, -235, -165, 470, 291, 14, white, blue, 3.3, v)
    box(c, -224, -154, 448, 252, 6, pale, cobalt, 1.8, e)
    dot(c, 0, 112, 3.2, cobalt, None, 0, b)
    if label:
        for i in range(3):
            dot(c, -200 + 16 * i, -126, 4, [cobalt, mid, mint][i], None, 0, b)
        line(c, (-223, -109), (223, -109), mid, 1.5, b)
        centered(c, label, 0, -27, 37, navy, "Medium", 390, b)
        if m:
            box(c, -154, 37, 308, 10, 5, ice, None, 2, b)
            box(c, -154, 37, 308 * sat(m), 10, 5, teal, None, 2, b)


def mobile(c, t, v, label="", m=0):
    shade(c, 0, 205, 124, 18, 0.19 * v)
    box(c, -99, -198, 198, 396, 28, white, blue, 3.5, v)
    e = gate(v, 0.1, 1)
    f = gate(v, 0.53, 0.96)
    box(c, -89, -188, 178, 376, 20, pale, cobalt, 1.65, e)
    box(c, -21, -176, 42, 6, 3, blue, None, 1, e)
    for a in [-126, -80]:
        line(c, (102, a), (102, a + 33), cobalt, 3, e)
    line(c, (-31, 174), (31, 174), cobalt, 4, f)
    for j in range(3):
        line(c, (-71 + j * 7, -149), (-71 + j * 7, -144 - j * 3), blue, 3.2, f)
    box(c, 41, -155, 28, 12, 2, white, blue, 1.6, f)
    box(c, 44, -152, 20, 6, 1, teal, None, 1, f)
    if label:
        centered(c, label, 0, 8, 31, navy, "Medium", 157, f)
    if m:
        box(c, -68, 51, 136, 8, 4, ice, None, 2, f)
        box(c, -68, 51, 136 * sat(m), 8, 4, teal, None, 2, f)


def mouse(c, t, v, key):
    shade(c, 0, 184, 137, 22, 0.21 * v)
    box(c, -109, -181, 218, 363, 100, white, blue, 3.4, v)
    e = gate(v, 0.12, 0.89)
    line(c, (0, -178), (0, -28), blue, 2.5, e)
    curve(c, [(-108, -13), (-42, -34, 42, -34, 108, -13)], blue, 2.5, e)
    if key in ("left", "right", "twice"):
        sign = -1 if key in ("left", "twice") else 1
        v0 = t % 2.5
        blink = max(0, sin(min(1, v0 * 2.5) * pi))
        if key == "twice":
            blink = max(blink, sin(sat((v0 - 0.45) * 2.5) * pi))
        c.save()
        c.scale(sign, 1)
        form(
            c,
            [(4, -177), (32, -177, 104, -163, 105, -80), (105, -20), (72, -30, 40, -33, 4, -32)],
            rgb(ice, sky, 0.44 + 0.56 * blink),
            None,
            0,
            v,
        )
        c.restore()
        for r in range(2):
            h = (v0 - r * 0.48) * 1.35
            if 0 < h < 1 and (r == 0 or key == "twice"):
                dot(c, sign * 58, -86, 17 + 59 * h, None, alpha(teal, 1 - ease(h)), 4, v)
        dot(c, sign * 58, -86, 11, teal, None, 1, e)
    box(c, -13, -130, 26, 58, 13, white, blue, 2.9, e)
    for i in range(4):
        line(c, (-6, -115 + i * 9), (6, -115 + i * 9), mid, 2, e)
    if key == "wheel":
        arrow(c, 0, -22 + 18 * sin(t * 3.3), 0, 66 + 18 * sin(t * 3.3), teal, 5, v, 18)


def page(c, t, v, title="", zipper=False, accent=blue):
    w = 224
    h = 292
    shade(c, 0, 155, 130, 19, 0.14 * v)
    form(c, [(-112, -146), (46, -146), (112, -80), (112, 146), (-112, 146)], white, accent, 3.25, v)
    p = gate(v, 0.21, 0.8)
    form(c, [(46, -146), (46, -80), (112, -80)], ice, accent, 2.2, p)
    if zipper:
        for i in range(8):
            k = gate(v, 0.17 + 0.048 * i, 0.54 + 0.048 * i)
            box(c, -17 + (i % 2) * 17, -143 + i * 14, 17, 10, 2, cobalt, None, 1, k)
        box(c, -15, -36, 30, 18, 4, white, blue, 2.5, p)
        form(c, [(-7, -26), (7, -26), (19, 18), (-19, 18)], ice, blue, 2.7, p)
        box(c, -7, 1, 14, 8, 2, white, blue, 1.8, p)
    else:
        for i in range(4):
            line(
                c,
                (-71, -55 + i * 30),
                (70 - (i == 3) * 46, -55 + i * 30),
                mid,
                2.65,
                gate(v, 0.14 + i * 0.11, 0.56 + i * 0.11),
            )
    centered(c, title, 0, 86, 42, accent, "Medium", 196, gate(v, 0.47, 0.87))


def folder(c, t, v, tag="", paper="", iszip=False):
    shade(c, 0, 153, 206, 31, 0.19 * v)
    form(
        c,
        [
            (-186, -118),
            (-186, -141, -165, -141),
            (-58, -141),
            (-34, -109),
            (158, -109),
            (186, -109, 186, -84),
            (186, 122),
            (-186, 122),
        ],
        ice,
        blue,
        3.5,
        v,
    )
    if paper:
        k = gate(v, 0.11, 0.92)
        save(c, 4, -28 - 83 * k + 5 * sin(t * 1.4), 0.76, 5)
        page(c, t, k, paper, iszip)
        c.restore()
    e = gate(v, 0.11, 0.88)
    form(
        c,
        [
            (-204, -43),
            (-205, -59, -187, -59),
            (185, -59),
            (204, -59, 201, -41),
            (184, 119),
            (183, 142, 156, 142),
            (-161, 142),
            (-184, 142, -186, 121),
        ],
        0xFFF6FBFF,
        blue,
        3.4,
        e,
    )
    line(c, (-183, -40), (181, -40), mid, 1.6, e)
    centered(c, tag, 0, 47, 36, navy, "Medium", 310, e)


def padlock(c, t, v, opened=0):
    e = gate(v, 0, 0.83)
    h = 41 * opened
    stroke(
        c,
        path(
            [
                (-72, -4),
                (-72, -78 - h),
                (-72, -184 - h, 72, -184 - h, 72, -78 - h),
                (72, 3 - 81 * opened),
            ]
        ),
        blue,
        10,
        e,
    )
    box(c, -116, -22, 232, 163, 27, white, blue, 4, v)
    dot(c, 0, 37, 19, ice, teal, 4, e)
    form(c, [(-6, 54), (-8, 92), (8, 92), (6, 54)], teal, None, 1, e)


def shield(c, t, v, style="check"):
    shade(c, 0, 198, 185, 24, 0.2 * v)
    form(
        c,
        [
            (0, -197),
            (97, -172, 164, -148),
            (158, -29),
            (156, 77, 84, 149, 0, 194),
            (-86, 150, -157, 76, -159, -29),
            (-163, -148),
            (-97, -172, 0, -197),
        ],
        white,
        blue,
        3.3,
        v,
    )
    f = gate(v, 0.19, 1)
    form(
        c,
        [
            (0, -170),
            (133, -127),
            (127, -16),
            (127, 66, 67, 126, 0, 162),
            (-66, 126, -127, 67, -127, -14),
            (-133, -127),
        ],
        pale,
        cobalt,
        2.3,
        f,
    )
    q = gate(v, 0.40, 1)
    if style == "check":
        checkmark(c, 0, 0, 89, q, teal, 9)
    elif style == "warning":
        line(c, (0, -83), (0, 19), warm, 12, q)
        dot(c, 0, 67, 10, warm, None, 1, q)
    else:
        save(c, 0, -16, 0.7)
        padlock(c, t, q)
        c.restore()


def bubbles(c, t, v, who, tag, accent=blue, reply=False):
    shade(c, -15, 106, 201, 24, 0.12 * v)
    l = -200
    r = 200
    u = -90
    b = 63
    w = 4.1
    form(
        c,
        [
            (l + 21, u),
            (r - 20, u),
            (r, u, r, u + 20),
            (r, b - 20),
            (r, b, r - 20, b),
            (147, b) if reply else (-96, b),
            (151, 100) if reply else (-148, 104),
            (91, b) if reply else (-144, b),
            (l + 21, b),
            (l, b, l, b - 21),
            (l, u + 21),
            (l, u, l + 21, u),
        ],
        white,
        accent,
        3,
        v,
    )
    k = gate(v, 0.3, 0.9)
    dot(c, l + 38, u + 35, 9, accent, None, 1, k)
    tx(c, who, l + 59, u + 43, 22, accent, "Medium", "l", 293, k)
    centered(c, tag, 0, 13, 31, navy, "Medium", 363, k)


def engraving(c, txt, x, y, v=1, sz=28, color=navy, lim=410):
    centered(c, txt, x, y + 8 * (1 - out(v)), sz, color, "Medium", lim, v)


def keycaps(c, t, v, keys, sz=1):
    ww = [max(104, measure(k, 29, "Medium") + 53) for k in keys]
    x = -(sum(ww) + (len(keys) - 1) * 42) * 0.5
    save(c, 0, 0, min(sz, 951 / max(2, -2 * x)))
    for i, key in enumerate(keys):
        w = ww[i]
        p = gate(v, 0.06 * i, 0.56 + 0.06 * i)
        if i:
            engraving(c, "+", x - 21, -5, p, 28, cobalt)
        shade(c, x + 0.5 * w, 56, w * 0.74, 18, 0.16 * p)
        depression = (
            10 * gate(t % 3.1, 0.91 + i * 0.21, 1.16 + i * 0.21) * (1 - gate(t % 3.1, 2.25, 2.54))
        )
        box(c, x, -42, w, 93, 12, ice, blue, 3.1, p)
        box(c, x, -59 + depression, w, 92, 12, white, blue, 3.1, p)
        box(c, x + 8, -51 + depression, w - 16, 76, 8, rgb(pale, ice, depression / 10), mid, 1.6, p)
        engraving(c, key, x + w * 0.5, -14 + depression, p, 30, navy, w - 23)
        x += w + 42
    c.restore()
