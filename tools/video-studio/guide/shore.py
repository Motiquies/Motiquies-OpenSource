"""Take 01. Match-drawn ink architecture in the coordinates of the first inlet frame.
All distances below use the 1280 × 720 projection, no stock illustration."""

from pen import *
import cv2

cv2.setNumThreads(1)
dry = 0xFF244993
far = 0xFF86A5C8
ultramarine = 0xFF0E377E
stone = 0xFF345EAD
charcoal = 0xFF12366F
hydro = 0xFF098995


def native(a, copy=True):
    return sk.Image.fromarray(
        a,
        colorType=sk.ColorType.kBGRA_8888_ColorType,
        alphaType=sk.AlphaType.kPremul_AlphaType,
        copy=copy,
    )


def still(fn, idx=0):
    vid = cv2.VideoCapture(str(ROOT / fn))
    vid.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ok, a = vid.read()
    vid.release()
    assert ok, fn
    return a


class Rush:
    def __init__(self, name):
        self.cap = cv2.VideoCapture(str(ROOT / name))
        if not self.cap.isOpened():
            raise IOError(name)
        self.n = int(self.cap.get(7))
        self.fps = self.cap.get(5)
        self.i = -1
        self.value = None

    def __call__(self, i):
        i = min(self.n - 1, max(0, round(i)))
        if self.i == i:
            return self.value
        if self.i > i or i > self.i + 30:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            self.i = i - 1
        while self.i < i - 1:
            self.cap.grab()
            self.i += 1
        ok, data = self.cap.read()
        assert ok, i
        self.i = i
        self.value = native(cv2.cvtColor(data, cv2.COLOR_BGR2BGRA))
        return self.value

    def close(self):
        self.cap.release()


def portrait(c, source, quad, w=1920, h=1080):
    mat = sk.Matrix()
    assert mat.setPolyToPoly([(0, 0), (w, 0), (w, h), (0, h)], quad)
    c.save()
    c.concat(mat)
    pic(c, source, 0, 0, w, h)
    c.restore()


def trace_image(frame, light=False):
    # Quiet, broad-edged contour extraction. No optical changes on a matching line.
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    n = cv2.bilateralFilter(g, 7, 16, 5)
    layer = cv2.Canny(n, 25 if not light else 31, 52 if not light else 67, L2gradient=True)
    layer = cv2.GaussianBlur(layer, (3, 3), 0.55)
    sz = frame.shape[:2]
    # Keep each pen line a transparent piece of paper.
    rep = np.zeros((*sz, 4), dtype="uint8")
    rep[:, :, 0] = layer * 0.64
    rep[:, :, 1] = layer * 0.32
    rep[:, :, 2] = layer * 0.07
    rep[:, :, 3] = layer
    return native(rep)


def wash(fr):
    # Two diluted washes, turquoise water and wisteria shadow.
    blur = cv2.bilateralFilter(cv2.resize(fr, (960, 540)), 9, 34, 5)
    g = cv2.cvtColor(blur, cv2.COLOR_BGR2GRAY)
    lut = np.array(
        [
            [0xC1, 0x82, 0x4B],
            [0xD8, 0xA8, 0x66],
            [0xE7, 0xC7, 0x9C],
            [0xED, 0xD7, 0xB6],
            [0xF1, 0xDF, 0xC4],
            [0xF8, 0xF2, 0xE7],
            [0xFF, 0xFF, 0xFF],
            [0xFF, 0xFF, 0xFF],
        ],
        dtype=np.uint8,
    )
    out = lut[g >> 5]
    b, green, r = cv2.split(blur)
    ids = np.logical_and((r.astype(float) - green > 9), r > 76)
    out[ids] = np.clip(out[ids].astype("int16") + [0, -6, 47], 0, 255)
    ret = cv2.GaussianBlur(out, (3, 3), 0.65)
    return native(cv2.cvtColor(ret, cv2.COLOR_BGR2BGRA))


def quill(c, pts, color, wt, t0, t1, t):
    if t <= t0:
        return
    u = sat((t - t0) / (t1 - t0))
    q = u * (2 - u)
    if wt < 2.1:
        curve(c, pts, color, wt, q)
        return
    length = np.cumsum([math.dist(a, b) for a, b in zip(pts, pts[1:])])
    total = length[-1]
    if total < 0.01:
        return
    last = 0
    for (x, y), (xx, yy), end in zip(pts, pts[1:], length):
        high = min(end, total * q)
        if high <= last:
            break
        norm = max(end - last, 0.01)
        vx = (xx - x) / norm
        vy = (yy - y) / norm
        rx, ry = x + vx * (high - last), y + vy * (high - last)

        def radius(where):
            return (
                wt
                * (
                    0.3
                    + 0.24 * math.sin(pi * (where / total) ** 0.84)
                    + 0.04 * math.sin(where * 0.038)
                )
                * (min(1, 0.04 + where / 16, 0.02 + (total * q - where) / 18))
            )

        r0 = radius(last)
        r1 = radius(high)
        if end - last > 50 and (last < 2 or abs(high - total * q) < 1):
            for b in [min(high, last + 17), max(last + 17, high - 19), high]:
                if b <= last or b > high:
                    continue
                j = radius(b)
                bx = x + vx * (b - last)
                by = y + vy * (b - last)
                form(
                    c,
                    [
                        (x - vy * r0, y + vx * r0),
                        (x + vy * r0, y - vx * r0),
                        (bx + vy * j, by - vx * j),
                        (bx - vy * j, by + vx * j),
                    ],
                    color,
                    None,
                )
                dot(c, bx, by, j, color)
                x, y = bx, by
                r0 = j
                last = b
            last = end
            continue
        form(
            c,
            [
                (x - vy * r0, y + vx * r0),
                (x + vy * r0, y - vx * r0),
                (rx + vy * r1, ry - vx * r1),
                (rx - vy * r1, ry + vx * r1),
            ],
            color,
            None,
        )
        dot(c, rx, ry, r1, color)
        last = end


def inkline(c, t):
    def f(start, duration, wt, *points, col=dry):
        if t > start:
            quill(c, points, col, wt, start, start + duration, t)

    def fine(start, pts, w=1.15, d=0.64, col=stone):
        if t > start:
            curve(c, pts, col, w, out((t - start) / d))

    # The jetty is the first vanishing line. Foreground shapes are the heaviest.
    f(
        -0.055,
        1.19,
        7.3,
        (161, 772),
        (160, 705),
        (153, 675),
        (205, 631),
        (232, 608),
        (276, 572),
        (277, 552),
        (200, 553),
        (242, 534),
        (278, 533),
        (278, 507),
        col=ultramarine,
    )
    f(
        0.13,
        1.2,
        5.3,
        (246, 713),
        (247, 691),
        (306, 645),
        (321, 614),
        (420, 612),
        (440, 564),
        (458, 526),
        (456, 497),
        col=ultramarine,
    )
    f(
        0.34,
        0.87,
        4.7,
        (196, 546),
        (196, 566),
        (222, 565),
        (224, 544),
        (254, 535),
        (262, 491),
        (277, 443),
        (304, 435),
        (413, 435),
        (442, 458),
        (441, 529),
        (432, 552),
        col=ultramarine,
    )
    f(
        0.51,
        0.84,
        4.85,
        (278, 441),
        (250, 511),
        (400, 511),
        (417, 437),
        (442, 462),
        (405, 488),
        (406, 558),
        (287, 558),
        (286, 514),
        col=ultramarine,
    )
    for i in range(8):
        y = 443 + i * 8
        fine(0.81 + 0.041 * i, [(277 - i * 3.65, y), (412 - i * 1.9, y), (439, y + 14)], 1.55, 0.64)
    for i in range(4):
        x = 310 + i * 18
        fine(1.25 + i * 0.07, [(x, 546), (x, 517), (x + 14, 517), (x + 14, 545)], 2)
    for i in range(9):
        y = 578 + i * 4
        fine(0.98 + 0.027 * i, [(275 - 4 * i, y), (414, y - 3)], 1.2, 0.66)
    for i in range(18):
        x = 168 + i * 6
        y = 693 - i * 4.58
        fine(1.13 + i * 0.026, [(x - 8, y), (x + 78, y - 4)], 0.84, 0.7)
    for i in range(2):
        x = 158 + 95 * i
        y = 678 - 5 * i
        f(
            1.24 + i * 0.12,
            0.65,
            4,
            (x, y + 27),
            (x - 5, y),
            (x + 11, y - 6),
            (x + 18, y - 1),
            (x + 18, y + 25),
            col=ultramarine,
        )
        fine(1.36 + i * 0.12, [(x - 4, y), (x + 8, y + 3), (x + 18, y - 2)], 1.6)
    # Reflected diagonal leads the eye to the bridge, then up the tower on the right.
    f(
        0.61,
        1.18,
        5.7,
        (1290, 603),
        (1212, 560),
        (1149, 536),
        (1016, 465),
        (950, 432),
        (925, 417),
        (953, 398),
        (970, 374),
        col=ultramarine,
    )
    f(0.70, 1.2, 3.6, (1301, 565), (1170, 500), (1050, 453), (932, 397), (921, 393), (916, 382))
    for dy in [8, 12, 23, 31]:
        fine(1.01 + dy * 0.01, [(928, 389 + dy), (1003, 421 + dy), (1292, 559 + dy)], 1.1)
    for x, y in [(1060, 456), (954, 410)]:
        fine(1.53, [(x, y), (x - 10, y + 95), (x - 19, y + 98), (x - 14, y + 9)], 2.5)
        fine(
            1.64,
            [(x, y), (x + 12, y - 66), (x + 12, y - 82), (x + 39, y - 82), (x + 37, y - 75)],
            1.9,
        )
    f(
        0.88,
        1.17,
        3.8,
        (924, 391),
        (934, 328),
        (943, 276),
        (944, 218),
        (976, 184),
        (1066, 184),
        (1097, 223),
        (1089, 246),
        (1070, 382),
        (1052, 409),
    )
    for i in range(4):
        y = 219 + i * 41
        x = 949 - i * 4
        f(
            1.1 + i * 0.087,
            0.84,
            3.5,
            (x - 7, y + 3),
            (x + 16, y - 13),
            (x + 133, y - 12),
            (x + 148, y + 3),
            (x + 144, y + 7),
            (x + 14, y + 7),
            (x - 7, y + 3),
        )
        for j in range(5):
            px = x + 22 + j * 24
            fine(
                1.65 + 0.038 * (i + j),
                [(px, y + 7), (px - 3, y + 31), (px + 13, y + 31), (px + 17, y + 7)],
                1.2,
            )
            fine(1.78 + 0.033 * (i + j), [(px + 3, y + 10), (px + 1, y + 29)], 0.93)
    for i in range(5):
        fine(
            1.74 + i * 0.05,
            [(1150 + 21 * i, 343), (1177 + 14 * i, 225), (1195 + 9 * i, 225), (1188 + 14 * i, 297)],
            2.2,
            col=far,
        )
    # Bay wall, tiny near house and garden pergola.
    f(
        0.69,
        1.02,
        3.55,
        (-10, 658),
        (40, 660),
        (145, 606),
        (144, 566),
        (134, 507),
        (25, 508),
        (-9, 525),
    )
    fine(1.22, [(0, 581), (31, 573), (47, 612), (147, 564), (131, 508), (50, 544), (0, 550)], 1.95)
    for i in range(8):
        fine(1.65 + 0.026 * i, [(43 + i * 12, 567 - i * 4), (44 + i * 12, 607 - i * 5)], 1.12)
    f(
        0.94,
        0.9,
        2.4,
        (97, 405),
        (198, 368),
        (385, 331),
        (425, 331),
        (270, 387),
        (170, 405),
        col=stone,
    )
    for i in range(6):
        x = 165 + 33 * i
        y = 403 - 8 * i
        fine(
            1.37 + 0.044 * i,
            [(x, y + 64 - i * 7), (x - 2, y), (x + 12, y - 1), (x + 17, y + 57 - i * 7)],
            1.72,
        )
    # left horizon
    fine(
        1.72,
        [
            (-16, 217),
            (26, 246),
            (50, 250),
            (78, 289),
            (43, 291),
            (51, 331),
            (72, 343),
            (70, 365),
            (226, 337),
            (221, 326),
            (172, 331),
            (170, 311),
            (159, 311),
            (155, 294),
        ],
        2.62,
        0.95,
        far,
    )
    fine(1.72, [(0, 317), (44, 318), (67, 375), (129, 363), (199, 360)], 1.12, 0.75)
    # station
    f(
        1.06,
        0.95,
        2.7,
        (233, 247),
        (256, 246),
        (278, 234),
        (316, 210),
        (347, 202),
        (466, 202),
        (464, 169),
        (456, 165),
        (481, 165),
        (473, 169),
        (489, 316),
        col=stone,
    )
    fine(1.35, [(464, 167), (474, 314), (484, 311)], 2)
    fine(1.31, [(482, 202), (641, 203), (715, 203), (962, 204)], 1.64, 0.98)
    fine(
        1.69,
        [
            (578, 312),
            (579, 261),
            (570, 257),
            (599, 233),
            (597, 246),
            (612, 256),
            (611, 263),
            (606, 263),
            (607, 322),
        ],
        1.76,
    )
    # central facade and gable
    f(
        1.14,
        1.30,
        4.05,
        (410, 626),
        (478, 623),
        (501, 576),
        (526, 503),
        (549, 500),
        (550, 480),
        (575, 472),
        (611, 467),
        (608, 455),
        (600, 414),
        (555, 393),
        (549, 371),
        (554, 325),
        (620, 323),
        (640, 319),
    )
    f(
        1.24,
        0.91,
        3.65,
        (608, 452),
        (711, 445),
        (714, 379),
        (681, 338),
        (644, 376),
        (646, 449),
        (600, 453),
        (598, 410),
    )
    fine(1.51, [(647, 382), (682, 346), (706, 381)], 2.1)
    for i in range(3):
        for j in range(2):
            x = 567 + 48 * i
            y = 376 + j * 46
            if j and not i:
                continue
            fine(
                1.67 + 0.052 * (i + j),
                [(x, y + 16), (x, y), (x + 31, y), (x + 31, y + 16), (x, y + 16)],
                1.68,
            )
            for a in [6, 15, 23]:
                fine(2.06 + 0.05 * i, [(x + a, y), (x + a, y + 15)], 0.8)
    fine(1.9, [(657, 444), (657, 425), (677, 411, 699, 424), (699, 446)], 2.2)
    # mascot, integrated into the skyline
    f(
        1.27,
        1.6,
        4.7,
        (630, 322),
        (630, 304),
        (645, 299),
        (645, 278),
        (639, 278),
        (639, 263),
        (628, 261),
        (628, 248),
        (637, 247),
        (637, 225),
        (646, 224),
        (645, 203),
        (635, 203),
        (635, 176),
        (640, 176),
        (644, 164),
        (652, 175),
        (655, 175),
        (656, 193),
        (667, 193),
        (666, 209),
        (680, 209),
        (680, 176),
        (687, 175),
        (692, 163),
        (700, 176),
        (705, 176),
        (704, 200),
        (712, 200),
        (711, 223),
        (719, 226),
        (722, 246),
        (730, 247),
        (729, 262),
        (722, 262),
        (719, 279),
        (714, 279),
        (714, 300),
        (722, 302),
        (723, 320),
        (711, 319),
        (711, 334),
        (693, 334),
        (693, 323),
        (677, 323),
        (676, 336),
        (656, 336),
        (656, 321),
        (629, 321),
        col=ultramarine,
    )
    fine(
        2.19,
        [
            (647, 201),
            (655, 199),
            (656, 218),
            (670, 218),
            (672, 209),
            (682, 209),
            (681, 219),
            (704, 219),
        ],
        1.75,
    )
    fine(
        2.17,
        [
            (657, 258),
            (659, 278),
            (703, 278),
            (703, 256),
            (691, 255),
            (689, 250),
            (665, 250),
            (665, 256),
            (657, 258),
        ],
        1.55,
    )
    for x in (667, 692):
        fine(2.28, [(x, 248), (x, 272), (x + 3, 272), (x + 3, 253)], 2.05)
    fine(
        2.27,
        [
            (643, 312),
            (650, 312),
            (650, 282),
            (666, 282),
            (666, 295),
            (691, 295),
            (691, 282),
            (702, 282),
            (702, 309),
            (718, 310),
        ],
        2.05,
    )
    fine(
        1.73,
        [
            (818, 421),
            (866, 460),
            (920, 486),
            (966, 486),
            (954, 474),
            (885, 434),
            (823, 407),
            (835, 384),
            (878, 380),
            (929, 391),
            (927, 440),
        ],
        2.12,
    )
    for x in [842, 865, 889, 913]:
        fine(
            2.01 + (x - 842) * 0.003,
            [
                (x, 419 + 0.54 * (x - 842)),
                (x, 377 + 0.56 * (x - 842)),
                (x + 6, 374 + 0.56 * (x - 842)),
            ],
            1.86,
        )
    # trees
    for i, (cx, cy, rx, ry) in enumerate(
        [
            (412, 402, 75, 33),
            (470, 369, 54, 32),
            (483, 331, 52, 25),
            (528, 390, 40, 43),
            (555, 342, 30, 21),
            (778, 348, 67, 51),
            (752, 316, 44, 24),
            (839, 349, 41, 31),
            (891, 361, 36, 19),
        ]
    ):
        g = random.Random(750 + i)
        pts = []
        for k in range(48):
            a = k * pi / 24
            z = 1 + g.uniform(-0.11, 0.08)
            x = cx + rx * cos(a) * z
            y = cy + ry * sin(a) * z
            if pts:
                pts.append((pts[-1][0] if k % 2 else x, y if k % 2 else pts[-1][1]))
            pts.append((x, y))
        pts.append(pts[0])
        q = t - 1.58 - i * 0.052
        if q <= 0:
            continue
        form(c, pts, rgb(white, 0xFFFFF2F9, gate(t, 2.34, 3.63)), stone, 2.15, out(q / 0.96))
        for j in range(11):
            ax = cx + rx * g.uniform(-0.75, 0.64)
            ay = cy + ry * g.uniform(-0.71, 0.63)
            fine(
                2.01 + i * 0.04 + 0.028 * j,
                [(ax - 4, ay + 5), (ax - 4, ay), (ax + 3, ay), (ax + 3, ay - 4), (ax + 10, ay - 4)],
                1.12,
                0.51,
                far,
            )
    for j, (x, y) in enumerate([(481, 440), (529, 429), (797, 405), (753, 410), (370, 435)]):
        if j == 4:
            continue
        f(
            1.68 + 0.13 * j,
            0.87,
            2.6,
            (x, y - 14),
            (x, y + 27),
            (x + 9, y + 27),
            (x + 9, y - 14),
            col=dry,
        )
    # Wind ripples and reflections drawn along water.
    g = random.Random(218)
    for i in range(83):
        x = g.uniform(502, 1265)
        y = g.uniform(467, 737)
        w = g.uniform(4, 55) * (y / 640) ** 2
        if (x > 804 and y < 506) or (x > 1000 and y < 597):
            continue
        fine(
            1.68 + (y - 460) * 0.004 + g.uniform(0, 1.21),
            [(x - w, y), (x + w * 0.34, y + g.randint(-2, 2)), (x + w, y)],
            g.uniform(0.7, 1.94),
            g.uniform(0.42, 0.91),
            col=0xFF99BACF,
        )
    for k, (x, y, w) in enumerate(
        [
            (-90, 46, 169),
            (137, 74, 180),
            (352, 90, 132),
            (652, 97, 71),
            (813, 11, 369),
            (732, 145, 116),
            (99, 161, 113),
            (527, 119, 56),
            (1023, 91, 259),
            (296, 10, 46),
        ]
    ):
        fine(
            2.13 + k * 0.091,
            [
                (x, y),
                (x + w * 0.51, y),
                (x + w * 0.75, y + 14),
                (x + w, y + 14),
                (x + w, y + 29),
                (x + w * 0.36, y + 30),
                (x + w * 0.33, y + 24),
                (x + 4, y + 24),
                (x, y),
            ],
            1.17,
            1.14,
            far,
        )
        fine(
            2.28 + k * 0.11,
            [
                (x + 3, y + 24),
                (x + 15, y + 31),
                (x + w * 0.34, y + 31),
                (x + w * 0.36, y + 36),
                (x + w * 0.85, y + 36),
                (x + w, y + 29),
            ],
            0.94,
            1.13,
            far,
        )
    # Terminate unfinished contours in the hillside and plantings.
    fine(
        1.49,
        [
            (1184, 416),
            (1168, 354),
            (1143, 327),
            (1145, 306),
            (1165, 312),
            (1180, 325),
            (1230, 325),
            (1241, 306),
            (1260, 314),
            (1251, 349),
            (1234, 349),
            (1233, 397),
            (1282, 414),
        ],
        2.6,
        1.07,
    )
    fine(2.16, [(230, 412), (241, 387), (293, 375), (329, 407), (331, 430)], 2.06, 0.7)
    fine(2.38, [(715, 450), (808, 451), (855, 450), (932, 474), (921, 482)], 1.71)
    fine(2.31, [(599, 444), (602, 455), (552, 463), (528, 464), (521, 498)], 1.58)
    fine(
        2.23,
        [
            (115, 473),
            (116, 455),
            (153, 452),
            (167, 442),
            (207, 449),
            (203, 476),
            (173, 473),
            (155, 498),
            (120, 488),
            (115, 477),
        ],
        1.72,
    )
    fine(2.2, [(248, 574), (263, 564), (277, 564), (276, 577)], 2.26)


def drift(c, t):
    # Breath of color beneath the ink, never a new board or background reset.
    for j, dy in enumerate([14, -7, 4, 9]):
        phase = math.sin(t * 1.11 + j * 2.74)
        pts = [
            (-180, 535 + dy),
            (200, 497 + dy, 298, 687 + phase * 25, 505, 631 + dy),
            (703, 598, 1067, 520 - 13 * phase, 1351, 632 + dy),
        ]
        s = (t - 1.69 - 0.12 * j) * 0.48
        if s > 0:
            curve(
                c,
                pts,
                alpha(0xFF2C9CB6, 0.15 + phase * 0.04),
                2 + j * 1.68,
                out(s),
                sat((s - 0.28) * 1.24),
            )


def text_in(c, txt, x, y, sz, k, col=ink, wt="Medium", align="l", maxw=None, opacity=1, delay=0.09):
    # A single traveling baseline, with no incoming title card.
    fw = measure(txt, sz, wt)
    if maxw and fw > maxw:
        sz = sz * maxw / fw
        fw = maxw
    at = x - (fw / 2 if align == "c" else fw if align == "r" else 0)
    if k <= 0 or opacity <= 0:
        return
    if k >= 1:
        tx(c, txt, x, y, sz, col, wt, align, maxw, opacity)
        return
    c.save()
    c.clipRect(R(at - sz, y - 1.1 * sz, fw + sz * 2, 1.38 * sz))
    for i, a in enumerate(txt):
        q = sat((k - i * delay) / max(0.4, 1 - (len(txt) - 1) * delay))
        tx(c, a, at, y + sz * 0.5 * (1 - out(q)), sz, col, wt, op=opacity * gate(q, 0, 0.72))
        at += measure(a, sz, wt)
    c.restore()


def white_mark(c, x, y, w, t, op=1, d=1.75):
    if t <= 0 or op <= 0:
        return
    n = round(93 * sat(t / d))
    img = loadpic(f"art/mark/{n:03}.png")
    pp = sk.Paint(AntiAlias=True)
    pp.setColorFilter(sk.ColorFilters.Blend(white, sk.BlendMode.kSrcIn))
    pp.setAlphaf(sat(op))
    c.drawImageRect(img, R(x, y, w, w * img.height() / img.width()), samp, pp)


def city_name(c, t):
    q = gate(t, 6.38, 7.4) * (1 - gate(t, 9.70, 10.44))
    if q <= 0:
        return
    c.drawRect(
        R(0, 400, 1920, 680),
        grad(0, 435, 0, 1074, alpha(ink, 0), alpha(ink, 0.38 * q), alpha(0xFF062441, 0.63 * q)),
    )
    # Let a foaming line extend from the pier, then act as a baseline to the welcome.
    curve(
        c,
        [
            (-78, 914),
            (314, 876, 374, 828, 586, 844),
            (736, 858, 814, 864, 1038, 847),
            (1398, 825, 1676, 795, 2024, 829),
        ],
        alpha(0xFFABF6F6, 0.92 * q),
        3.3,
        out((t - 6.42) / 2.5),
        gate(t, 7.12, 9.48),
    )
    text_in(c, "欢迎来到", 397, 868, 87, (t - 6.74) / 1.02, white, "Medium", opacity=q)
    white_mark(c, 781, 722, 779, t - 7.02, q, 1.9)
    u = gate(t, 7.86, 8.79)
    if u > 0:
        line(c, (756, 945), (837, 945), alpha(0xFF8EE5DC, q), 2.6, u)
        line(c, (1164, 945), (1083, 945), alpha(0xFF8EE5DC, q), 2.6, u)
        text_in(c, "动 静 交 映", 960, 958, 35, u, white, "Medium", "c", 194, q)


class InkOpening:
    def __init__(self):
        self.a = Rush("footage/inlet.mp4")
        self.b = Rush("footage/path.mp4")
        first = still("footage/inlet.mp4")
        self.wash = wash(first)
        self.lines = trace_image(first)
        self.end = still("footage/path.mp4", 157)
        self.engraving = trace_image(self.end)
        self.lastwash = wash(self.end)
        self.solid = native(cv2.cvtColor(self.end, cv2.COLOR_BGR2BGRA))
        self.first = self.a(0)
        self.blue = None
        self.field = washseed()

    def close(self):
        self.a.close()
        self.b.close()

    def __call__(self, c, fr):
        t = fr / 60
        c.clear(white)
        if fr < 646:
            if t < 6.92:
                c.save()
                zoom = 1 + 0.31 * (1 - ease((t + 0.7) / 6.33))
                c.translate(960 + (zoom - 1) * 542, 540 - (zoom - 1) * 458)
                c.scale(zoom, zoom)
                c.translate(-960, -540)
                pic(
                    c,
                    self.wash,
                    0,
                    0,
                    W,
                    H,
                    0.26 * gate(t, 1.92, 3.62) + 0.71 * gate(t, 3.31, 5.27),
                )
                if self.blue:
                    pic(c, self.blue, 0, 0, W, H, 1 - gate(t, 4.64, 6.72))
                elif t > 4.2:
                    buf, s, z = surface()
                    z.clear(0)
                    z.scale(1.5, 1.5)
                    inkline(z, 4.39)
                    self.blue = s.makeImageSnapshot()
                    pic(c, self.blue, 0, 0, W, H)
                else:
                    c.save()
                    c.scale(1.5, 1.5)
                    inkline(c, t)
                    drift(c, t)
                    c.restore()
                pic(c, self.lines, 0, 0, W, H, 0.65 * gate(t, 2.15, 4.84))
                if t > 4.32:
                    paintin(c, self.first, self.field, (t - 4.32) / 1.46)
                c.restore()
            if fr >= 326:
                pic(c, self.a(fr - 326), 0, 0, W, H, gate(t, 5.43, 5.85))
            city_name(c, t)
        elif fr < 804:
            vid = self.b(fr - 646)
            pic(c, vid, 0, 0, W, H)
            s = gate(t, 12.91, 13.55)
            pic(c, self.lastwash, 0, 0, W, H, s * 0.46)
            c.drawColor(alpha(white, s * 0.64))
            pic(c, self.engraving, 0, 0, W, H, s * 0.71)
        else:
            pullout(c, t - 13.4, self.engraving, self.lastwash, self.solid)


# END INTRO
def washseed():
    r = np.random.default_rng(607)
    y, x = np.indices((540, 960), np.float32)
    phase = np.hypot((x - 496) / 634, (y - 270) / 357) * 0.84 + 0.11 * np.sin(x * 0.016 + y * 0.038)
    for f, v in [(8, 0.12), (20, 0.06), (50, 0.027), (125, 0.009), (240, 0.006)]:
        phase += (
            cv2.resize(
                r.standard_normal((f, int(f * 1.8))).astype("f"),
                (960, 540),
                interpolation=cv2.INTER_CUBIC,
            )
            * v
        )
    return np.clip(phase * 181 + 35, 1, 249).astype("uint8")


def paintin(c, img, seed, q):
    if q >= 1:
        pic(c, img, 0, 0, W, H)
        return
    tone = np.arange(256, dtype=np.float32)
    field = cv2.LUT(seed, np.clip(((q * 299 - tone) / 42) * 255, 0, 255).astype("uint8"))
    overlay = sk.Image.fromarray(
        field.reshape(540, 960, 1), colorType=sk.ColorType.kAlpha_8_ColorType
    )
    c.saveLayer(None, None)
    pic(c, img, 0, 0, W, H)
    brush = sk.Paint(AntiAlias=True)
    brush.setBlendMode(sk.BlendMode.kDstIn)
    c.drawImageRect(overlay, R(0, 0, W, H), samp, brush)
    c.restore()


# desk plate follows
# Blue-ink workstation placed in the same harbour. All objects share a virtual lens.
def mapped(c, pts, w, h):
    mat = sk.Matrix()
    assert mat.setPolyToPoly([(0, 0), (w, 0), (w, h), (0, h)], pts)
    c.save()
    c.concat(mat)


def studio_sky(c):
    c.clear(white)
    c.drawRect(R(-1900, -950, 5700, 1810), grad(0, -10, 180, 841, 0xFFEFF7FF, white, white))
    save(c, -142, -156, 1.66, op=0.134)
    inkline(c, 4.4)
    c.restore()
    for x in [-1206, -464, 116, 1353, 2210, 3120]:
        line(c, (x, -450), (x, 792), 0xFFABC2DF, 4)
        line(c, (x + 15, -450), (x + 15, 792), 0xFFD2E2F3, 16)
    line(c, (-1375, 565), (3084, 565), 0xFF9DB8D4, 3)
    line(c, (-1411, 575), (3077, 575), 0xFFCCDFF0, 8)
    form(c, [(-1412, 631), (2994, 610), (3231, 1823), (-1621, 1811)], white, 0xFF9BBADA, 2.4)
    c.drawRect(R(-1294, 655, 4354, 1410), grad(0, 666, 33, 1198, 0xFFF7FAFF, white, 0xFFE9F4FF))
    for k in range(6):
        line(c, (-1070, 644 + 98 * k), (2954, 628 + 79 * k), 0xFFE6F1FB, 1.24)
    shade(c, 935, 785, 793, 89, 0.13)


def console(c, when=99):
    mapped(
        c,
        [
            project(x, y, z)
            for x, y, z in [(-159, 17, 150), (159, 17, 150), (159, 14, 265), (-159, 14, 265)]
        ],
        610,
        174,
    )
    box(c, 0, 6, 610, 174, 21, ice, navy, 4)
    box(c, 0, 0, 610, 174, 21, white, navy, 4)
    for j in range(5):
        x = 15
        widths = [
            [1] * 14,
            [1.3] + [1] * 12 + [0.7],
            [1.6] + [1] * 11 + [1.4],
            [1.75] + [1] * 10 + [2.25],
            [1, 1, 1, 1, 5, 1, 1, 1, 1, 1],
        ][j]
        for k, w in enumerate(widths):
            q = out((when - 0.01 * (k + j)) / 0.36)
            box(c, x, 13 + j * 30, 41.5 * w - 5, 25, 4, ice if j != 4 else pale, stone, 1.54, q)
            if (j + k) % 3:
                line(c, (x + 9, 22 + j * 30), (x + 16, 22 + j * 30), mid, 2, q)
            x += 41.5 * w
    c.restore()
    shade(c, 1352, 835, 85, 21, 0.19)
    save(c, 1347, 805, 0.95, -12)
    box(c, -53, -61, 106, 121, 40, ice, navy, 3)
    box(c, -53, -67, 106, 119, 40, white, navy, 3)
    line(c, (-53, -18), (53, -18), stone, 1.8)
    line(c, (0, -16), (0, -66), navy, 1.8)
    box(c, -6, -53, 12, 24, 6, 0xFF90BBDA, navy, 2)
    c.restore()


def brushpot(c):
    save(c, 120, 737, 1.14)
    shade(c, -6, 0, 154, 22, 0.18)
    for i in [-1, 1]:
        for j in range(3):
            save(c, i * 12, -63, 1, i * (10 + 21 * j))
            form(
                c,
                [(0, 0), (-14, -85, -16, -96, 6, -158 + j * 36), (17, -103, 23, -77, 0, 0)],
                0xFFE2F7F7,
                hydro,
                1.7,
            )
            curve(c, [(1, 0), (2, -78, 7, -125 + j * 26)], 0xFF65ABAE, 1.5)
            c.restore()
    form(c, [(-60, -94), (53, -92), (41, 0), (-43, 0)], white, navy, 2.6)
    form(c, [(-61, -93), (-31, -92), (-22, 0), (-43, 0)], ice, None)
    box(c, -64, -98, 122, 19, 4, white, navy, 2.6)
    for z in range(3):
        line(c, (-32, -56 + z * 9), (29, -56 + z * 9), mid, 1.8)
    c.restore()


# Real-world millimetres. All four corners, stand and keyboard share a pinhole camera.
# 24 inch 16:9 monitor, 6.45 inch phone on a shallow folding stand.
_eye = np.asarray((-89.0, 360.0, 1430.0))
_fwd = np.asarray((59.0, 180.0, 0.0)) - _eye
_fwd /= np.linalg.norm(_fwd)
_right = np.cross(_fwd, (0, 1, 0))
_right /= np.linalg.norm(_right)
_vert = np.cross(_right, _fwd)


def project(x, y, z):
    p = np.array((x, y, z)) - _eye
    k = 2700 / np.dot(p, _fwd)
    return float(960 + k * np.dot(_right, p)), float(425 - k * np.dot(_vert, p))


def cellcorner(x, y):
    # The top leans away from the user by 11°. The right-hand edge turns inwards.
    a, b = math.radians(17), math.radians(11)
    return project(
        360 + x * math.cos(a) + y * math.sin(a) * math.sin(b),
        28 + y * math.cos(b),
        112 + x * math.sin(a) - y * math.sin(b) * math.cos(a),
    )


DESK = [project(x, y, 0) for x, y in [(-265.6, 385.8), (265.6, 385.8), (265.6, 87), (-265.6, 87)]]
PALM = [cellcorner(x, y) for x, y in [(-34, 146.88), (34, 146.88), (34, 0), (-34, 0)]]


def phone_shadow(c, q):
    foot = [project(x, 0, z) for x, z in [(313, 24), (396, 34), (400, 131), (310, 126)]]
    shade(c, 1553, 811, 146, 28, 0.19 * q)
    form(c, foot, 0xFFE1F3FA, stone, 2.42, q)
    form(
        c, [project(*p) for p in [(362, 0, 49), (376, 78, 75), (395, 0, 120)]], white, navy, 2.3, q
    )
    form(
        c,
        [
            project(x, y, z)
            for x, y, z in [(321, 0, 117), (390, 0, 126), (393, 30, 121), (322, 30, 105)]
        ],
        0xFFA8C8E7,
        stone,
        2.5,
        q,
    )


def computerStand(c):
    foot = [
        project(x, y, z) for x, y, z in [(-86, 5, 64), (86, 5, 64), (86, 5, -27), (-86, 5, -27)]
    ]
    form(c, [foot[0], foot[1], project(86, 0, 64), project(-86, 0, 64)], ice, navy, 2.2)
    form(c, foot, ice, navy, 2.8)
    form(
        c,
        [project(x, y, -2) for x, y in [(-20, 128), (20, 128), (20, 6), (-20, 6)]],
        0xFFEFF6FF,
        navy,
        2.3,
    )
    form(
        c,
        [project(x, y, -2) for x, y in [(-18, 71), (18, 71), (18, 59), (-18, 37)]],
        0xFFCCDBEF,
        None,
    )


@lru_cache(1)
def deskbg():
    b, s, c = surface(2220, 1260)
    c.translate(150, 90)
    studio_sky(c)
    brushpot(c)
    computerStand(c)
    console(c)
    mapped(c, DESK, 1920, 1080)
    box(c, -40, -38, 2001, 1188, 30, 0xFFC9E1F6, charcoal, 6.4)
    box(c, -32, -33, 1984, 1178, 27, white, charcoal, 4.5)
    box(c, -11, -12, 1942, 1104, 9, 0xFFD3E7FC, dry, 2.5)
    for xx in range(1735, 1789, 16):
        dot(c, xx, 1112, 3.8, navy)
    dot(c, 1844, 1111, 8, mint, teal, 2.5)
    line(c, (168, 1113), (276, 1113), mid, 3.5)
    c.restore()
    return s.makeImageSnapshot()


def phone_ink(c, q=1):
    box(c, -29, -40, 548, 1155, 69, 0xFF83A7D6, navy, 9, q)
    box(c, -20, -40, 544, 1151, 65, white, navy, 6, q)
    box(c, -7, -8, 514, 1096, 53, 0xFFE2F5FC, navy, 4, q)
    box(c, 523, 209, 9, 76, 5, white, navy, 3, q)
    box(c, 523, 309, 9, 133, 5, white, navy, 3, q)


def phone_glass(c, fn):
    mapped(c, PALM, 500, 1080)
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(0, 0, 500, 1080), 50, 50), True)
    fn(c)
    c.restore()
    box(c, 173, -25, 154, 9, 4, navy)
    dot(c, 364, -20, 6, mid, navy, 3)
    box(c, 163, 1090, 174, 9, 4, stone)
    c.restore()


def phoneplate(c, screen=None, reveal=1):
    if reveal < 0.003:
        return
    phone_shadow(c, reveal)
    mapped(c, PALM, 500, 1080)
    phone_ink(c, reveal)
    c.restore()
    if reveal > 0.80:
        phone_glass(
            c,
            lambda z: (
                pic(z, screen, 0, 0, 500, 1080, gate(reveal, 0.80, 1))
                if screen
                else z.drawColor(pale)
            ),
        )


def workstation_curve(c, t):
    curve(
        c,
        [(1342, 153), (1426, 132, 1523, 177, 1550, 265), (1572, 338, 1543, 375, 1540, 457)],
        teal,
        4.5,
        out((t - 1.31) / 1.24),
        gate(t, 2.14, 3.01),
    )


def cameralift(c, u, amount=1, pan=0):
    targets = [(0, 0), (1920, 0), (1920, 1080), (0, 1080)]
    pts = [
        (mix(a, (x - 946) * amount + 946 + pan, u), mix(b, (y - 560) * amount + 560, u))
        for (a, b), (x, y) in zip(targets, DESK)
    ]
    mat = sk.Matrix()
    assert mat.setPolyToPoly(DESK, pts)
    c.save()
    c.concat(mat)
    pic(c, deskbg(), -150, -90, 2220, 1260)


def pcglass(c, fn):
    mapped(c, DESK, 1920, 1080)
    c.clipRect(R(-1, -1, 1922, 1082))
    fn(c)
    c.restore()


@lru_cache(1)
def laneplates():
    src = still("footage/path.mp4", 157)
    return trace_image(src), wash(src), native(cv2.cvtColor(src, cv2.COLOR_BGR2BGRA))


def pullout(c, t, eng=None, wa=None, s=None):
    if not eng:
        eng, wa, s = laneplates()
    q = ease((t - 0.062) / 2.43)
    cameralift(c, q, amount=1.056 - 0.056 * gate(t, 0.2, 3.2))

    def screen(z):
        v = gate(13.4 + t, 12.91, 13.55)
        pic(z, s, 0, 0, W, H)
        pic(z, wa, 0, 0, W, H, v * 0.46)
        z.drawColor(alpha(white, v * (0.64 - 0.52 * gate(t, 0.64, 2.63))))
        pic(z, eng, 0, 0, W, H, (0.71 - 0.34 * gate(t, 1.7, 3.06)) * v)
        for j in range(2):
            curve(
                z,
                [
                    (-200, 1030 + j * 7),
                    (510, 890, 643, 601, 798, 560),
                    (867, 540, 934, 553, 991, 533),
                    (1200, 420, 1362, 250, 2103, 70),
                ],
                alpha(blue, 0.82 - j * 0.3),
                5 - j * 3,
                out((t - 0.3) / 1.84),
                gate(t, 0.91, 2.82),
            )

    pcglass(c, screen)
    tt = out((t - 1.34) / 1.16)
    workstation_curve(c, t)
    phoneplate(c, None, tt)
    c.restore()


# END WORKSTATION
