from seaside import *

# All panels have fixed coordinates in the Seaside save. Positive tilt turns right edge away.
# clip | world X, Y, Z | width in blocks | direction of street | horizontal tilt
panels = [
    (0, -227.8, 67.97, 6.04, 2.74, 0, 21),
    (6, -227.0, 65.64, 5.02, 1.50, 0, 35),
    (7, -224.2, 66.76, 2.82, 2.84, 0, 25),
    (24, -223.3, 65.64, 6.45, 2.56, 0, 23),
    (10, -222.1, 69.66, 6.6, 2.83, 0, 18),
    (8, -218.4, 67.8, 5.26, 2.81, 0, 25),
    (2, -215.6, 65.9, 4.64, 2.53, 0, 26),
    (22, -211.6, 67.3, 7.52, 2.36, 0, 23),
    (25, -208.1, 68.68, 5.4, 2.62, 10, 19),
    (37, -215.2, 69.98, 3.3, 3.8, 0, 15),
    (3, -227.75, 67.39, 15.4, 2.72, 0, -28),
    (21, -226.1, 65.36, 14.06, 2.24, 0, -26),
    (20, -223.45, 68.99, 14.33, 3.13, 0, -19),
    (30, -221.85, 66.47, 17.9, 1.96, 0, -28),
    (33, -219.28, 65.66, 14.0, 1.63, 0, -23),
    (31, -217.3, 68.19, 15.86, 3.26, 0, -22),
    (1, -213.7, 66.1, 17.4, 3.45, 0, -32),
    (35, -208.2, 67.3, 15.18, 1.66, 0, -24),
    (40, -211.3, 68.37, 14.2, 2.91, 0, -25),
    (41, -206.2, 65.72, 14.9, 2.88, 0, -20),
    (44, -203.3, 67.35, 15.24, 2.37, 0, -23),
    (34, -204.7, 66.53, 9.2, 1.6, 42, -16),
    (39, -202.5, 68.5, 5.9, 3.25, 53, -19),
    (4, -205.5, 65.53, 3.8, 2.1, 71, -25),
    (11, -212.88, 65.65, 1.33, 2.90, 90, 19),
    (28, -206.73, 65.16, -1.18, 1.01, 90, -35),
    (29, -205.02, 65.51, -7.47, 2.15, 90, -32),
    (26, -213.54, 65.22, -8.4, 1.3, 90, 20),
    (36, -207.18, 65.22, -12.37, 1.10, 90, -40),
    (14, -214.44, 65.21, -15.64, 2.05, 90, 36),
    (13, -208.26, 65.46, -19.2, 2.23, 90, -25),
    (15, -212.65, 65.04, -23.45, 1.21, 90, 30),
    (42, -207.1, 65.96, -26.65, 1.96, 90, -30),
    (18, -212.35, 66.6, -30.42, 2.48, 90, 30),
]


def init_windows(name, arrange, rate=60, entrances=None, motion=None, exit_times=None):
    global cam, zbuf, cache, windows, frame_rate
    frame_rate = rate
    cache = {}
    cam = np.loadtxt("take/" + name + ".csv", delimiter=",")
    assert len(cam) == rate * 18 and np.all(cam[:, 0] == np.arange(rate * 18))
    zbuf = np.memmap(
        "take/" + name + ".zbuf", mode="r", dtype="<u2", shape=(len(cam), H // 2, W // 2)
    )
    windows = [[] for j in range(len(cam))]
    layout = arrange(cache, panels)
    for i, x, y, z, w, heading, tilt in layout:
        present = []
        size = cache[i].shape
        height = w * size[1] / size[2]
        angle = math.radians(heading + tilt)
        vx, vz = math.sin(angle), math.cos(angle)
        for j, (_, px, py, pz, yaw, pitch, fy, *_) in enumerate(cam):
            rad = math.radians(yaw)
            dx, dz = -math.sin(rad), math.cos(rad)
            cx, cy, cz = dx * (z - pz) - dz * (x - px), y - py, dx * (x - px) + dz * (z - pz)
            opacity = 1.0
            if entrances and i in entrances:
                enter, seconds = entrances[i]
                progress = (j / rate - enter) / seconds
                if progress <= 0:
                    continue
                if progress < 1:
                    if motion is None:
                        e = smooth(progress)
                        cy -= min(1.55, 0.76 * height) * (1 - e) ** 1.6
                        opacity = smooth(progress * 1.72)
                    else:
                        cy -= min(1.55, 0.76 * height) * (1 - motion.settle(progress))
                        opacity = motion.soft(progress * 1.72)
            if exit_times and i in exit_times:
                cy += 0.085 * height * motion.leave(1 - (exit_times[i] - j) / 16)
            rx, rz = dx * vz - dz * vx, dx * vx + dz * vz
            f = fy * H / 2
            if cz < 0.38 or cz > 26 or cz * rx - cx * rz < 0.3:
                continue
            ends = [-w / 2, w / 2]
            xp = [W / 2 + f * (cx + rx * u) / max(0.01, cz + rz * u) for u in ends]
            yp = [
                H / 2 - f * (cy + v) / max(0.01, cz + rz * u)
                for u in ends
                for v in (-height / 2, height / 2)
            ]
            x0, x1 = max(0, int(min(xp)) - 2), min(W, int(max(xp)) + 3)
            y0, y1 = max(0, int(min(yp)) - 2), min(H, int(max(yp)) + 3)
            if x1 <= x0 or y1 <= y0:
                continue
            present.append((j, (cz, i, x0, x1, y0, y1, cx, cy, rx, rz, f, w, height, opacity)))
        if present:
            a, b = present[0][0], present[-1][0]
            for j, record in present:
                windows[j].append((*record, (j - a) / max(1, b - a)))
            print(i, a, b, flush=True)


def smooth(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def memories(im, t, with_depth=False):
    j = round(t * frame_rate)
    if not windows[j] and not with_depth:
        return
    depth = Image.fromarray(zbuf[j].astype("float32") * 0.01).resize(
        (W, H), Image.Resampling.NEAREST
    )
    if with_depth:
        visible = np.array(depth)
    for cz, i, x0, x1, y0, y1, cx, cy, rx, rz, f, w, h, opacity, u, *placement in sorted(
        windows[j], reverse=True
    ):
        # inverse perspective map, resolving visibility against this frame's game z-buffer
        tw, th = x1 - x0, y1 - y0
        X = x0 - W / 2
        Y = y0 - H / 2
        D = f * rx - X * rz
        K = cz * rx - cx * rz
        if abs(D) < 0.00001:
            continue
        source = cache[i]
        sw, sh = source.shape[2], source.shape[1]
        ax = (cz / w - 0.5 * rz) * sw / D
        bx = (0.5 * D + (X * cz - f * cx) / w) * sw / D
        ay = -(0.5 + cy / h) * rz * sh / D
        by = K * sh / (h * D)
        cy0 = ((0.5 + cy / h) + Y * K / (h * D)) * sh
        coeff = (ax, 0, bx, ay, by, cy0, -rz / D, 0)
        xs = np.arange(tw, dtype="float32") + 0.5
        zs = f * K / np.maximum(0.0001, D - xs * rz)
        if placement:
            zs *= placement[0]
        a = np.asarray(depth.crop((x0, y0, x1, y1)))
        vis = np.clip((a - zs + 0.018) * 12, 0, 1)
        alpha = 0.97 * smooth((25 - cz) / 9) * smooth((cz - 0.55) / 1.65) * opacity
        if alpha < 0.003 or not np.any(vis):
            continue
        pos = u * (len(source) - 1)
        k = min(len(source) - 2, int(pos))
        if hasattr(source, "at"):
            pic = source.at(t * 30, u)
        else:
            pic = Image.blend(Image.fromarray(source[k]), Image.fromarray(source[k + 1]), pos - k)
        pic = pic.transform((tw, th), Image.Transform.PERSPECTIVE, coeff, Image.Resampling.BILINEAR)
        # Integrate the colored light of the world and a restrained bloom at the edge.
        mist = 0.075 + 0.12 * smooth(cz / 18)
        tint = smooth((t - 4.9) / 0.6)
        pic = Image.blend(
            pic,
            Image.new(
                "RGB",
                pic.size,
                (round(177 - 32 * tint), round(185 - 56 * tint), round(194 - 68 * tint)),
            ),
            mist,
        )
        # Analytic edge antialiasing in screen pixels
        den = np.maximum(0.0001, 1 - rz / D * xs)
        U = (ax * xs + bx) / den
        V = (ay * xs + cy0 + by * (np.arange(th, dtype="float32")[:, None] + 0.5)) / den
        vis *= np.clip(np.minimum(U, sw - U) * tw / sw + 0.5, 0, 1)
        vis *= np.clip(np.minimum(V, sh - V) * th / sh + 0.5, 0, 1)
        mask = Image.fromarray((vis * (alpha * 255)).astype("uint8")).filter(
            ImageFilter.GaussianBlur(0.64)
        )
        im.paste(pic, (x0, y0), mask)
        if with_depth:
            area = visible[y0:y1, x0:x1]
            np.minimum(area, zs, out=area, where=vis * alpha > 0.55)
    if with_depth:
        return visible
