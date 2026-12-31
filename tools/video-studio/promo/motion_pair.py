"""Motion shared by the 60 fps portrait and landscape cuts."""

from functools import lru_cache
import math
from PIL import Image
import numpy as np


def sat(t):
    return max(0.0, min(1.0, t))


def soft(t):
    t = sat(t)
    return t * t * t * (10 + t * (6 * t - 15))


def wave_ease(t):
    # Symmetric, with equal beat centre. Keep part of a sine for a smoother takeoff.
    t = sat(t)
    return 0.35 * (0.5 - 0.5 * math.cos(t * math.pi)) + 0.65 * soft(t)


def settle(t):
    # Hermite approach and a small, damped return. One peak, no oscillation.
    t = sat(t)
    if t < 0.69:
        r = t / 0.69
        return 1.044 * (1 - (1 - r) ** 3 * (1 + 2.24 * r))
    return 1 + 0.044 * (1 - soft((t - 0.69) / 0.31))


def leave(t):
    t = sat(t)
    return t * t * t * (4 - 3 * t)


def writing(t):
    t = sat(t)
    return 0.12 * t + 0.88 * (1 - (1 - t) ** 3 * (1 + 2.4 * t))


@lru_cache(None)
def mark_fields():
    from logo_geometry import prepare

    return prepare()


@lru_cache(6)
def mark(n, wide=False):
    rgb, alpha, yy, xx, pos, total = mark_fields()
    q = writing(n / 92.4)
    progress = np.clip((q * (total + 12) - pos) / 12, 0, 1)
    ink = rgb.copy()
    ink[yy, xx, 3] = np.rint(alpha * progress**2 * (3 - 2 * progress)).astype("uint8")
    im = Image.fromarray(ink)
    return im.resize((1102, 260) if wide else (920, 217), Image.Resampling.LANCZOS)
