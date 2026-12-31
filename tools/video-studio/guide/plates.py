from studio import *


def project(c, fn, x, y, sc, t, v, *args, theta=0):
    if v < 0.001:
        return
    save(c, x, y + (1 - out(v)) * 19, sc * (0.96 + 0.04 * out(v)), theta)
    fn(c, t, v, *args)
    c.restore()


def rack(c, t, v):
    for i in [2, 1, 0]:
        z = i * 92 - 105
        vv = gate(v, (2 - i) * 0.07, 0.76 + (2 - i) * 0.085)
        form(
            c, [(-141, z - 61), (-72, z - 109), (197, z - 109), (143, z - 61)], pale, blue, 2.5, vv
        )
        form(c, [(142, z - 61), (197, z - 109), (197, z - 21), (142, z + 20)], ice, blue, 2.5, vv)
        box(c, -141, z - 61, 283, 82, 6, white, blue, 2.7, vv)
        for j in range(6):
            box(c, -123 + j * 21, z - 40, 12, 39, 2, pale, cobalt, 1.6, vv)
        for j in range(3):
            dot(
                c,
                56 + j * 28,
                z - 19,
                7,
                rgb(ice, mint, sat(sin(3 * t - i * 0.5 - j * 1.7) * 1.2)),
                teal,
                1.7,
                vv,
            )


def desk(c, t, v, txt="Motiquies"):
    project(c, computer, 0, -29, 1, t, v, txt)
    shade(c, -21, 197, 322, 53, 0.14 * v)
    f = gate(v, 0.12, 0.93)
    form(c, [(-215, 145), (211, 145), (253, 234), (-257, 234)], white, blue, 2.7, f)
    for i in range(5):
        n = 12 if i < 4 else 6
        w = (404 + i * 13) / n
        x = -(n * w) * 0.5
        y = 152 + i * 15
        for j in range(n):
            k = gate(v, 0.27 + (i + j) * 0.019, 0.68 + (i + j) * 0.019)
            box(c, x + j * w, y, w - 4, 11, 2, ice if j == n - 1 else white, cobalt, 1.24, k)
    project(c, mouse, 320, 152, 0.338, t, f, "left", theta=10)
    curve(
        c,
        [(304, 94), (275, 16, 420, 22, 398, -77), (381, -149, 314, -113, 235, -92)],
        mid,
        2.12,
        gate(v, 0.2, 1),
    )


def eye(c, t, v):
    form(
        c,
        [(-151, 0), (-89, -119, 88, -119, 151, 0), (77, 121, -82, 116, -151, 0)],
        white,
        blue,
        3,
        v,
    )
    dot(c, 0, 0, 72, ice, cobalt, 3, v)
    dot(c, 11 * sin(t), 0, 34, blue, None, 1, v)
    dot(c, 11 * sin(t) + 16, -12, 12, white, None, 1, v)


def processor(c, t, v, word):
    for j in range(10):
        for side in (1, -1):
            p = gate(v, 0.15 + j * 0.018, 0.48 + j * 0.05)
            d = side * 164
            box(c, -115 + 24 * j, min(d, side * 123), 11, 43, 1, white, blue, 1.85, p)
            box(c, min(d, side * 123), -115 + 24 * j, 43, 11, 1, white, blue, 1.85, p)
    box(c, -130, -130, 260, 260, 24, white, blue, 3.4, v)
    box(c, -110, -110, 220, 220, 14, pale, mid, 2.2, gate(v, 0, 1))
    dot(c, -88, -86, 6, teal, None, 1, v)
    engraving(c, word, 0, 1, gate(v, 0.29, 0.88), 43, navy, 199)


def maptiles(c, t, v):
    shade(c, 0, 173, 302, 33, 0.12 * v)
    for j in range(3):
        x = -263 + j * 174
        d = 1 - j % 2 * 2
        y = -170 + 30 * d
        e = gate(v, j * 0.11, 0.70 + j * 0.11)
        form(
            c,
            [(x, y), (x + 174, y - 60 * d), (x + 174, y + 302 - 60 * d), (x, y + 302)],
            pale if j == 1 else white,
            blue,
            3,
            e,
        )
        for m in range(4):
            yy = y + 54 + m * 57
            curve(
                c,
                [
                    (x + 8, yy),
                    (
                        x + 82,
                        yy - 45 + sin(m + j) * 36,
                        x + 130,
                        yy + 21 - d * 61,
                        x + 164,
                        yy - 57 * d,
                    ),
                ],
                alpha(mid, 0.84),
                2,
                e,
            )
        for m in [37, 102, 137]:
            line(
                c,
                (x + m, y + 21 - m * d * 0.345),
                (x + m, y + 277 - m * d * 0.345),
                alpha(mid, 0.35),
                1.45,
                e,
            )
    curve(
        c,
        [(-226, 87), (-125, 120, -83, -122, 3, -63), (57, -32, 106, 44, 181, -18)],
        teal,
        4.2,
        gate(v, 0.27, 0.92),
        dash=(8, 10),
    )
    dot(c, -226, 87, 13, white, teal, 5, v)
    save(c, 181, -18 - 6 * sin(2.5 * t), 1)
    form(
        c,
        [
            (0, 0),
            (-27, -41, -54, -70, -51, -96),
            (-46, -160, 49, -160, 51, -96),
            (54, -67, 34, -50, 0, 0),
        ],
        ice,
        teal,
        4,
        gate(v, 0.53, 1),
    )
    dot(c, 0, -92, 19, white, teal, 3, v)
    c.restore()


def meter(c, t, v, name, value, ratio, colour):
    f = gate(v, 0.17, 0.84)
    a = -220
    sweep = 260
    shade(c, 0, 156, 164, 26, 0.12 * v)
    c.drawArc(R(-161, -161, 322, 322), a, sweep * f, False, paint(ice, 22))
    if v > 0:
        for i in range(17):
            ar = (a + sweep * i / 16) * pi / 180
            line(
                c,
                (137 * cos(ar), 137 * sin(ar)),
                (122 * cos(ar), 122 * sin(ar)),
                alpha(mid, 0.94),
                1.7,
                gate(v, 0.015 * i, 0.66 + 0.02 * i),
            )
    c.drawArc(R(-161, -161, 322, 322), a, sweep * ratio * herm(v), False, paint(colour, 13.4))
    engraving(c, value, 0, -6, f, 48, navy, 238)
    engraving(c, name, 0, 65, f, 26, detail, 210)


def download(c, t, v):
    shade(c, 0, 165, 214, 26, 0.19 * v)
    form(
        c,
        [
            (-47, 27),
            (-145, 27),
            (-264, 27, -253, -144, -142, -133),
            (-110, -258, 65, -251, 87, -160),
            (142, -197, 201, -149, 188, -95),
            (277, -87, 269, 29, 143, 27),
            (47, 27),
        ],
        white,
        blue,
        3,
        v,
    )
    q = gate(v, 0.21, 1)
    dy = 11 * sin(2.3 * t)
    arrow(c, 0, -83 + dy, 0, 88 + dy, teal, 7, q, 46)
    curve(c, [(-118, 83), (-118, 137), (118, 137), (118, 83)], blue, 4, q)


def blocks(c, t, v, title=""):
    def iso(x, y, z):
        return 77 * (x - z), -86 * y + 42 * (x + z)

    for x, y, z in [(0, 0, 0), (0, 1, 0), (1, 0, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1)]:
        k = gate(v, 0.057 * (x + y + z), 0.7 + 0.08 * (x + y + z))
        f = lambda a, b, d: iso(x + a, y + b + (1 - k) * 1.25, z + d)
        a, b, d, e, g, h, i = [
            f(*j)
            for j in [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1), (1, 0, 0), (1, 0, 1), (0, 0, 1)]
        ]
        form(c, [b, d, h, g], ice, blue, 2.4, k)
        form(c, [d, e, i, h], white, blue, 2.4, k)
        form(c, [a, b, d, e], 0xFFD9F5F3 if y else pale, blue, 2.4, k)
    if title:
        engraving(c, title, 0, 218, v, 33, teal, 404)


def board(c, t, v, words):
    # A four-stop destination rail, each item draws its own footprint
    n = len(words)
    w = min(277, 940 / (n - 0.5))
    coords = [((i - (n - 1) * 0.5) * w, 52 - 91 * (i % 2)) for i in range(n)]
    for i in range(n - 1):
        a, b = coords[i]
        x, y = coords[i + 1]
        route(c, a + 30, b, x - 30, y, t - i * 0.33, gate(v, 0.04 + i * 0.09, 0.46 + i * 0.12))
    for i, (x, y) in enumerate(coords):
        u = gate(v, 0.013 + 0.105 * i, 0.585 + 0.109 * i)
        dot(c, x, y, 30, white, blue, 3, u)
        dot(c, x, y, 13, mint, None, 1, u)
        engraving(c, words[i], x, y + (91 if not i % 2 else -91), u, 33, navy, w - 8)


def diagram(c, t, name, items, v, detailtxt=""):
    d = list(items) + [""] * 6
    e = gate(v, 0.12, 1)
    f = gate(v, 0.21, 1)
    sh = lambda fn, x, y, sc, q, *args, **kwargs: project(c, fn, x, y, sc, t, q, *args, **kwargs)
    label = lambda text, x, y, v=v, col=navy, sz=33, lim=430: engraving(
        c, text, x, y, v, sz, col, lim
    )
    if name == "desk":
        sh(desk, -83, -38, 1.185, v, d[0] or "Motiquies")
    elif name in ["both", "device", "pair"]:
        sh(computer, -162, -41, 1.17, v, d[0] or "Windows")
        sh(mobile, 281, -49, 1.09, e, d[1] or "安卓")
        label(d[2], -162, 222, e)
        label(d[3], 281, 222, e, teal)
    elif name in ["extract", "copy", "move", "zip", "double"]:
        route(c, -142, -22, 99, -22, t, e, teal)
        if name == "extract":
            sh(page, -285, -27, 1.25, v, d[0] or "ZIP", True)
            sh(folder, 295, -8, 0.99, e, d[1], "CMD")
        if name == "zip":
            sh(page, -270, -36, 1.21, v, "ZIP", True)
            sh(computer, 250, -32, 1, e, d[1], 0.53 + sin(t * 0.7) * 0.18)
        if name == "double":
            sh(page, -265, -35, 1.24, v, d[0], True)
            sh(page, 258, -35, 1.24, e, d[1], True, teal)
        if name in ["copy", "move"]:
            sh(folder, -290, -15, 0.95, v, d[0], d[4] or "")
            sh(folder, 271, -22, 1, e, d[1], d[5] or "")
            a = herm((t % 3.8) / 3.8)
            save(c, 0, 0, 1, 0, f * min(1, 6 * a, (1 - a) * 6))
            sh(
                page,
                -223 + 446 * a,
                -103 - 106 * sin(pi * a),
                0.5,
                1,
                "",
                False,
                teal,
                theta=-12 + 24 * a,
            )
            c.restore()
        label(d[2], -274, 219, e, navy, 33, 438)
        label(d[3], 262, 219, f, teal, 33, 458)
    elif name in ["key", "keys"]:
        sh(keycaps, 0, -49, 1.32, v, d[0].split("+"), 1.20)
        label(d[1], 0, 143, e, teal, 37, 896)
    elif name == "mouse":
        for i, y in enumerate(["left", "twice", "right"]):
            x = (i - 1) * 330
            k = gate(v, 0.10 * i, 0.74 + i * 0.12)
            sh(mouse, x, -35, 0.936, k, y)
            label(d[i] or ["单击", "双击", "右击"][i], x, 204, k, teal if i == 1 else navy, 32, 301)
    elif name == "ram":
        sh(meter, -250, -17, 1.19, v, d[0], d[1], 0.985, blue)
        sh(meter, 246, -17, 1.19, e, d[2], d[3], float(d[4] or ".5"), teal)
        label(d[5], 0, 218, e, detail, 30, 900)
    elif name == "chip":
        for i, title in enumerate(d[:3]):
            x = (i - 1) * 340
            k = gate(v, i * 0.125, 0.72 + i * 0.12)
            sh(processor, x, -49, 0.88, k, title)
            label(d[i + 3], x, 183, k, navy, 31, 298)
    elif name in ["shield", "warning", "lock", "privacy"]:
        sh(shield, -201, -2, 1.25, v, {"shield": "check", "warning": "warning"}.get(name, "lock"))
        for j, w in enumerate(d[:3]):
            p = gate(v, 0.2 + j * 0.11, 0.52 + j * 0.105)
            y = (j - 1) * 105
            if not w:
                continue
            if name == "warning":
                dot(c, 59, y, 17, white, warm, 2.7, p)
                line(c, (51, y), (67, y), warm, 3.4, p)
            else:
                dot(c, 59, y, 18, white, teal, 2.6, p)
                checkmark(c, 59, y, 10, p, teal, 2.8)
            tx(c, w, 100, y + 12, 34, navy, "Medium", "l", 406, p)
    elif name == "book":
        sh(page, -165, -12, 1.33, v, d[0] or "LOG", False)
        sh(eye, 168, -19, 0.96, e)
        label(d[1], 0, 231, f, teal, 34, 750)
    elif name in ["chat", "binding", "messages"]:
        sh(bubbles, -140, -113, 1.25, v, d[0], d[1], blue, False)
        sh(bubbles, 104, 118, 1.18, e, d[2], d[3], teal, True)
        if name == "binding":
            sh(padlock, 314, -146, 0.56, f)
    elif name == "command":
        sh(bubbles, 0, -81, 1.89, v, d[0], d[1], teal, False)
        sh(keycaps, 0, 165, 1, e, d[2].split("+") if d[2] else ["Enter"], 1)
    elif name in ("cloud", "network", "world", "map", "update", "play", "speed"):
        if name in ("cloud", "update"):
            sh(download, -36, 6, 1.15, v)
        elif name == "map":
            sh(maptiles, 0, -19, 1.15, v)
        elif name == "play":
            sh(blocks, 0, -24, 1.3, v)
        else:
            route(c, -231, 31, 192, -52, t, e)
            sh(computer, -315, -21, 0.78, v, d[0] or "客户端")
            sh(rack, 240, 0, 1, e)
            if d[2]:
                label(d[2], -26, -125, f, teal, 34, 339)
        label(d[1], 0, 237, e, navy, 34, 885)
    elif name == "list":
        board(c, t, v, items)
    elif name == "packs":
        for i, a in enumerate(items[:3]):
            x = (i - 1) * 324
            k = gate(v, i * 0.102, 0.79 + i * 0.10)
            sh(page, x, -35, 1.009, k, a.split("/")[0], i == 2, teal if i == 2 else blue)
            label(a.split("/")[-1], x, 192, k, navy, 32, 311)
    else:
        raise KeyError(name)


# end drawings
