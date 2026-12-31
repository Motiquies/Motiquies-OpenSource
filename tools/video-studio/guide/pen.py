"""Hand drawn vector animation kit for the Motiquies first journey master."""

import math, random, os, sys
from math import sin, cos, sqrt, pi, atan2, tan
from pathlib import Path
from functools import lru_cache
import skia as sk
import numpy as np

ROOT = Path(__file__).resolve().parent
ink = 0xFF112C50
navy = 0xFF153E80
blue = 0xFF154DA3
cobalt = 0xFF2765C4
ice = 0xFFE3F1FF
pale = 0xFFF5F9FF
mid = 0xFF829FCB
detail = 0xFF46698E
sky = 0xFF72CAF1
teal = 0xFF087F8B
mint = 0xFF40C8C9
warm = 0xFFD05333
amber = 0xFFE8AC4D
white = 0xFFFFFFFF
black = 0xFF000000
W = 1920
H = 1080
aa = sk.Paint.kStroke_Style
samp = sk.SamplingOptions(sk.FilterMode.kLinear)
R = sk.Rect.MakeXYWH


def sat(q):
    return 0 if q < 0 else 1 if q > 1 else q


def ease(q):
    q = sat(q)
    return q * q * (3 - 2 * q)


def herm(q):
    q = sat(q)
    return q * q * q * (q * (q * 6 - 15) + 10)


def out(q):
    # A calligraphic take-off, rapid downstroke and a softer landing.
    q = sat(q)
    return q * q * (10 + q * (-20 + q * (15 - 4 * q)))


def gate(x, a, b):
    return ease((x - a) / (b - a))


def mix(a, b, q):
    return a + (b - a) * q


def alpha(rgb, opacity):
    return rgb & 0xFFFFFF | (round(((rgb >> 24) & 255) * sat(opacity)) << 24)


def rgb(a, b, t):
    return sum(round(mix(a >> n & 255, b >> n & 255, t)) << n for n in (0, 8, 16, 24))


@lru_cache(4096)
def paint(color, width=0, dash=None):
    p = sk.Paint(AntiAlias=True, Color=int(color))
    if width > 0:
        # Stronger key-lines at phone playback sizes. Hairline paper details stay subordinate.
        a = (int(color) >> 24) / 255
        amount = gate(a, 0.23, 0.84)
        width = width + (min(1.48, 0.46 + 0.37 * width) * amount if width < 5.8 else 1.45 * amount)
        p.setStyle(aa)
        p.setStrokeWidth(float(width))
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if dash:
        p.setPathEffect(sk.DashPathEffect.Make(dash, 0))
    return p


def grad(x, y, tx, ty, *colors, stops=None):
    p = sk.Paint(AntiAlias=True)
    p.setShader(
        sk.GradientShader.MakeLinear([sk.Point(x, y), sk.Point(tx, ty)], list(colors), stops)
    )
    return p


def path(points, closed=False):
    p = sk.Path()
    for j, pt in enumerate(points):
        if not j:
            p.moveTo(*pt)
        elif len(pt) == 2:
            p.lineTo(*pt)
        elif len(pt) == 4:
            p.quadTo(*pt)
        elif len(pt) == 6:
            p.cubicTo(*pt)
        else:
            raise ValueError(pt)
    if closed:
        p.close()
    return p


def stroke(c, p, color=blue, width=2, q=1, start=0, dash=None):
    if q <= start or q <= 0 or (color >> 24) == 0:
        return
    if q < 0.9999 or start > 0:
        unit = sk.PathMeasure(p, False)
        end = unit.getLength()
        dst = sk.Path()
        if not unit.getSegment(end * start, end * min(1, q), dst, True):
            return
        p = dst
    c.drawPath(p, paint(color, width, dash))


def curve(c, pts, col=blue, w=2, q=1, start=0, dash=None):
    stroke(c, path(pts), col, w, q, start, dash)


def line(c, a, b, col=blue, w=2, q=1):
    if q > 0:
        c.drawLine(*a, mix(a[0], b[0], sat(q)), mix(a[1], b[1], sat(q)), paint(col, w))


def form(c, pts, fill=white, edge=blue, w=2, q=1):
    if q <= 0:
        return
    p = path(pts, True)
    if fill:
        c.drawPath(p, paint(alpha(fill, gate(q, 0.07, 0.72))))
    if edge and w > 0:
        stroke(c, p, edge, w, q)


@lru_cache(128)
def chip_tint(color):
    b, s, c = surface(8, 8)
    c.clear(color)
    return s.makeImageSnapshot()


def box(c, x, y, w, h, r=0, fill=white, edge=None, lw=2, q=1):
    if q <= 0 or w <= 0 or h <= 0:
        return
    rc = R(x, y, w, h)
    if fill:
        color = alpha(fill, gate(q, 0.04, 0.75))
        if (color >> 24) != 255 and w * h > 18000:
            c.save()
            c.clipRRect(sk.RRect.MakeRectXY(rc, r, r), True)
            pic(c, chip_tint(color), x - 1, y - 1, w + 2, h + 2)
            c.restore()
        elif color >> 24:
            c.drawRoundRect(rc, r, r, paint(color))
    if edge:
        if q >= 1:
            c.drawRoundRect(rc, r, r, paint(edge, lw))
        else:
            stroke(c, sk.Path().addRoundRect(rc, r, r), edge, lw, q)


def dot(c, x, y, r, f=blue, edge=None, w=2, q=1):
    if q <= 0 or r <= 0:
        return
    if f:
        c.drawCircle(x, y, r, paint(alpha(f, gate(q, 0, 0.55))))
    if edge:
        if q < 1:
            c.drawArc(R(x - r, y - r, r * 2, r * 2), -90, 360 * q, False, paint(edge, w))
        else:
            c.drawCircle(x, y, r, paint(edge, w))


def ellipse(c, x, y, rx, ry, f=ice, b=None, w=2, q=1):
    if q <= 0:
        return
    if f:
        c.drawOval(R(x - rx, y - ry, rx * 2, ry * 2), paint(alpha(f, gate(q, 0, 0.55))))
    if b:
        c.drawArc(R(x - rx, y - ry, rx * 2, ry * 2), -90, min(q, 1) * 360, False, paint(b, w))


@lru_cache(16)
def airbrush(col=blue):
    a = np.linspace(-1, 1, 296, dtype="float32")
    m = np.clip(1 - (np.hypot(a[None, :], a[:, None]) - 0.23) / 0.77, 0, 1)
    m = m * m * (3 - 2 * m)
    return sk.Image.fromarray(
        (
            m[:, :, None]
            * np.float32([col & 255, (col >> 8) & 255, (col >> 16) & 255, (col >> 24) & 255])
        ).astype("uint8"),
        colorType=sk.ColorType.kBGRA_8888_ColorType,
        alphaType=sk.AlphaType.kPremul_AlphaType,
    )


def haze(c, x, y, rx, ry, col=white, op=0.88):
    if rx < 1 or ry < 1 or op <= 0:
        return
    pic(c, airbrush(col), x - rx, y - ry, rx * 2, ry * 2, op)


def shade(c, x, y, rx, ry, op=0.16):
    haze(c, x, y, rx, ry, blue, op)


def checkmark(c, cx, cy, r=19, v=1, col=teal, width=5):
    curve(
        c,
        [(cx - r * 0.76, cy), (cx - r * 0.2, cy + 0.57 * r), (cx + r * 0.9, cy - 0.65 * r)],
        col,
        width,
        v,
    )


def arrow(c, x1, y1, x2, y2, color=blue, w=3, q=1, tip=13):
    if q <= 0:
        return
    x, y = mix(x1, x2, q), mix(y1, y2, q)
    a = atan2(y2 - y1, x2 - x1)
    line(c, (x1, y1), (x, y), color, w)
    for d in (-0.56, 0.56):
        line(
            c,
            (x, y),
            (x - tip * cos(a + d) * sat(q * 4), y - tip * sin(a + d) * sat(q * 4)),
            color,
            w,
        )


def save(c, x=0, y=0, scale=1, deg=0, op=1):
    if op < 0.999:
        c.saveLayerAlpha(None, round(sat(op) * 255))
    else:
        c.save()
    c.translate(x, y)
    if deg:
        c.rotate(deg)
    if scale != 1:
        c.scale(scale, scale)


def iconmove(c, x, y, r, q):
    save(c, x, y, r * (0.90 + 0.10 * out(q)), 0, gate(q, 0, 0.27))


def surface(w=W, h=H):
    buf = np.empty((h, w, 4), np.uint8)
    s = sk.Surface.MakeRasterDirect(
        sk.ImageInfo.Make(w, h, sk.ColorType.kBGRA_8888_ColorType, sk.AlphaType.kPremul_AlphaType),
        buf,
    )
    return buf, s, s.getCanvas()


fontroot = Path(os.environ.get("MQ_FONTS", str(ROOT / "fonts")))


@lru_cache(None)
def face(wt):
    f = fontroot / ("HarmonyOS_Sans_SC_" + wt + ".ttf")
    if not f.exists():
        raise FileNotFoundError(f)
    return sk.Typeface.MakeFromData(sk.Data.MakeWithCopy(f.read_bytes()))


@lru_cache(768)
def font(sz, wt="Regular"):
    f = sk.Font(face(wt), float(sz))
    f.setSubpixel(True)
    f.setLinearMetrics(True)
    f.setHinting(sk.FontHinting.kNone)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f


@lru_cache(12288)
def measure(t, sz, wt="Regular"):
    return font(sz, wt).measureText(t)


def tx(c, t, x, y, sz, color=ink, wt="Regular", align="l", mx=None, op=1):
    if not t or op <= 0:
        return 0
    fw = measure(t, sz, wt)
    if mx and fw > mx:
        sz = math.floor(10 * sz * mx / fw) / 10
        fw = measure(t, sz, wt)
    if align == "c":
        x -= fw * 0.5
    if align == "r":
        x -= fw
    c.drawString(t, x, y, font(sz, wt), paint(alpha(color, op)))
    return fw


def centered(c, t, x, y, sz, col=ink, wt="Medium", mx=None, op=1):
    return tx(c, t, x, y + sz * 0.343, sz, col, wt, "c", mx, op)


@lru_cache(56)
def loadpic(filename):
    p = Path(filename)
    if not p.is_absolute():
        p = ROOT / p
    data = sk.Data.MakeWithCopy(p.read_bytes())
    if data is None:
        raise FileNotFoundError(str(p))
    img = sk.Image.MakeFromEncoded(data)
    if img is None:
        raise ValueError(p)
    return img.makeRasterImage()


def pic(c, img, x, y, w, h=None, op=1, src=None):
    if op <= 0 or w <= 0:
        return
    if isinstance(img, (Path, str)):
        img = loadpic(str(img))
    if src is None:
        src = (0, 0, img.width(), img.height())
    if h is None:
        h = w * src[3] / src[2]
    if h <= 0:
        return
    c.drawImageRect(
        img, R(*src), R(x, y, w, h), samp, None if op > 0.999 else paint(alpha(white, op))
    )


def spin(c, x, y, rad, t, v=1, col=blue):
    for k in range(3):
        c.drawArc(
            R(x - rad, y - rad, 2 * rad, 2 * rad),
            t * 153 + k * 120,
            67 * v,
            False,
            paint(alpha(col, 0.94 - k * 0.22), 5),
        )


def guide_cursor(c, x, y, hit=0, tap=False, s=1, opacity=1):
    from choreography import glide, settle

    if opacity <= 0:
        return
    for a in (0, 0.16):
        q = (hit - a) / 0.84
        if 0 < q < 1:
            dot(
                c,
                x,
                y,
                (15 + 47 * settle(q)) * s,
                None,
                alpha(teal, opacity * (1 - glide(q)) * 0.88),
                3,
            )
    if not tap:
        save(c, x, y, s * (1 - 0.135 * max(0, sin(pi * min(1, hit * 3.8)))))
        pts = [(-1, -1), (4, 43), (15, 31), (26, 51), (36, 45), (24, 26), (41, 24)]
        form(c, [(a + 1, b + 3) for a, b in pts], alpha(navy, opacity * 0.26), None)
        form(c, pts, alpha(navy, opacity), alpha(white, opacity), 3.3)
        c.restore()
    else:
        dot(c, x, y, 19 * s, alpha(teal, opacity * 0.38), alpha(white, opacity), 3)
        dot(c, x, y, 9 * s, alpha(white, opacity), alpha(teal, opacity), 2)


def mark(c, x, y, w, t, opacity=1, dur=1.78):
    n = round(93 * sat(t / dur))
    pic(c, f"art/mark/{n:03}.png", x, y, w, op=opacity)
