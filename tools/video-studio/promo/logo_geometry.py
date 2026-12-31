"""Re-use the approved Spell path geometry and original RGBA artwork."""

from seaside import logo, sp, np, math


def prepare():
    data = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-threads",
            "2",
            "-filter_threads",
            "1",
            "-ss",
            "2.5",
            "-i",
            str(logo),
            "-frames:v",
            "1",
            "-vf",
            "crop=1653:390:387:474",
            "-pix_fmt",
            "rgba",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    ink = np.frombuffer(data, np.uint8).reshape(390, 1653, 4)
    yy, xx = np.where(ink[:, :, 3] > 0)
    alpha = ink[yy, xx, 3].astype("float32")
    colors = ink[yy, xx, :3].astype("float32")
    coordx = x = (xx.astype("float32") + 387.5) / 3
    coordy = y = (yy.astype("float32") + 474.5) / 3

    def oval(cx, cy, rx, ry):
        return [
            (cx + rx * math.cos(a), cy + ry * math.sin(a))
            for a in np.linspace(-1.08, -1.08 - math.tau, 42)
        ]

    m = x < 228
    teal = m & ((x < 178.2) | ((colors[:, 1] - colors[:, 0]) > 22) | ((x < 186) & (y > 224)))
    dark = m & ~teal
    stem = teal & (x < 148.2)
    diag = teal & ~stem
    pos = np.full(x.shape, np.nan)
    cursor = 0.0
    lengths = []

    def trace(mask, specs):
        nonlocal cursor
        x, y = coordx[mask], coordy[mask]
        dist = np.full(x.shape, np.inf)
        along = np.zeros(x.shape)
        start = cursor
        for _, __, pts in specs:
            for a, b in zip(pts, pts[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                length = math.hypot(dx, dy)
                u = np.clip(((x - a[0]) * dx + (y - a[1]) * dy) / (length * length), 0, 1)
                dd = (x - a[0] - dx * u) ** 2 + (y - a[1] - dy * u) ** 2
                chosen = dd < dist
                dist[chosen] = dd[chosen]
                along[chosen] = cursor + u[chosen] * length
                cursor += length
        pos[mask] = along
        lengths.append((start, cursor))

    trace(stem, [(0, 0, [(141.5, 167), (141.5, 255)])])
    trace(diag, [(0, 0, [(146, 168), (185, 229)])])
    trace(dark, [(0, 0, [(181, 226), (214, 170), (214, 257)])])

    def glyphtrace(lo, hi, *specs):
        trace((x >= lo) & (x < hi), specs)

    # These are the approved nine letter paths, in drawing order.
    glyphtrace(228, 299, (0.33, 0.36, oval(266, 224, 24.6, 27)))
    glyphtrace(
        299,
        350,
        (0.49, 0.29, [(318, 179), (318, 232), (319, 242), (323, 248), (331, 250), (346, 247)]),
        (0.57, 0.137, [(300, 198), (346, 198)]),
    )
    glyphtrace(
        350, 375, (0.645, 0.18, [(362, 190), (362, 256)]), (0.743, 0.075, [(362, 166), (362, 182)])
    )
    glyphtrace(
        375, 451, (0.736, 0.335, oval(412, 224, 23.3, 27)), (0.94, 0.264, [(436, 190), (436, 286)])
    )
    glyphtrace(
        451,
        520,
        (
            0.935,
            0.288,
            [(465, 190), (465, 233), (467, 241), (472, 248), (484, 251), (495, 248), (505, 236)],
        ),
        (1.096, 0.183, [(507, 190), (507, 258)]),
    )
    glyphtrace(
        520, 551, (1.147, 0.164, [(536, 190), (536, 256)]), (1.25, 0.071, [(536, 167), (536, 182)])
    )
    glyphtrace(
        551,
        620,
        (
            1.214,
            0.38,
            [
                (564, 221),
                (609, 221),
                (604, 206),
                (596, 199),
                (584, 196),
                (573, 199),
                (563, 208),
                (562, 226),
                (566, 240),
                (575, 248),
                (588, 251),
                (599, 249),
                (608, 240),
            ],
        ),
    )
    glyphtrace(
        620,
        690,
        (
            1.39,
            0.33,
            [
                (667, 209),
                (659, 199),
                (646, 196),
                (635, 199),
                (630, 206),
                (631, 214),
                (636, 219),
                (654, 225),
                (663, 230),
                (665, 237),
                (662, 245),
                (653, 250),
                (639, 250),
                (632, 246),
                (626, 238),
            ],
        ),
    )
    assert np.isfinite(pos).all()
    return ink, alpha, yy, xx, pos.astype("float32"), cursor
