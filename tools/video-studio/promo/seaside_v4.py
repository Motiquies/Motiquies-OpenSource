from seaside import *


def smooth(x):
    x = max(0, min(x, 1))
    return x * x * (3 - 2 * x)


B = Image.Resampling.BICUBIC
L = Image.Resampling.BILINEAR


def stream(source, vf, format="rgb24"):
    return sp.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-threads",
            "2",
            "-filter_threads",
            "1",
            "-i",
            str(source),
            "-an",
            "-vf",
            vf,
            "-pix_fmt",
            format,
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=sp.PIPE,
    )


def frame(stream, w, h, mode="RGB"):
    raw = stream.stdout.read(w * h * len(mode))
    assert len(raw) == w * h * len(mode)
    return Image.frombytes(mode, (w, h), raw)


from street_windows import init_windows, memories

name = "summer60"
FPS = 60
from avenue_titles import draw_volume, ease, address


def street_titles(im, j, d):
    if j <= 318:
        draw_volume(im, d, j, "2026", -212.4, 68.55, 10.53, 5.7, 0.19, (0, 1), 1)
    if 600 <= j < 920:
        draw_volume(
            im, d, j, "感谢有你", -209.55, 67.65, -33.1, 4.35, 0.105, (1, 0), ease((j - 628) / 56)
        )


def expose(im, t):
    # Grade the street first; treat each panel as an emissive surface in the same view.
    p = smooth((t - 2) / 11.85)
    im = im.point(
        [
            min(255, round((i / 255) ** (0.986 - 0.026 * p) * 255 * (0.74 + 0.26 * p) * k))
            for k in (1.055, 1.016, 0.977)
            for i in range(256)
        ]
    )
    j = round(t * FPS)
    if j <= 318 or 600 <= j < 920:
        street_titles(im, j, memories(im, t, True))
    else:
        memories(im, t)
    zoom = 1.085 + 0.065 * smooth(t / 16.4)
    a, b = W * 0.5 / zoom, H * 0.5 / zoom
    im = im.resize((W, H), B, (W * 0.5 - a, H * 0.5 - b, W * 0.5 + a, H * 0.5 + b))
    im.paste((15, 7, 13), (0, 0, W, H), vignette)
    return im
