from motion_pair import *
from PIL import ImageDraw, ImageColor
import random


@lru_cache(16)
def wave(offset):
    t = (offset + 7) / 14
    top = 1920 - 1982 * wave_ease(t) - 64 * soft(t * 2 - 1)
    x = np.arange(1080, dtype="float32") + 0.5
    edge = top + 1240 - np.sqrt(1240**2 - (x - 540) ** 2)
    y = np.arange(1920, dtype="float32")[:, None] + 0.5
    return Image.fromarray(np.uint8(255 * np.clip(0.5 + (y - edge) / 3, 0, 1)))


def rise(t):
    return round(81 * (1 - settle((t + 0.065) / 0.26)) - 34 * leave((t - 0.86) / 0.19))


@lru_cache(6)
def shower(j):
    rng = random.Random(791 + j)
    return [
        (
            rng.uniform(0, 1080),
            rng.uniform(1720, 2500),
            rng.uniform(-146, 146),
            rng.uniform(-10, 10),
            rng.uniform(8, 20),
            rng.uniform(3.0, 4.6),
        )
        for k in range(26)
    ]


def confetti(im, f, i, times, colors):
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(i, max(i - 6, -1), -1):
        u = (f - times[j] + 7) / 60
        if not 0 < u < 1 or j == len(times) - 2:
            continue
        for k, (x0, travel, wind, spin, size, drag) in enumerate(shower(j)):
            p = (1 - math.exp(-drag * u)) / (1 - math.exp(-drag))
            a = k + spin * (0.77 * p + 0.23 * u)
            x = x0 + wind * p + 23 * math.sin(a) * u
            y = 1960 + ((x0 - 540) / 54) ** 2 - travel * p + 195 * u * u
            if y > 1950 or y < -30:
                continue
            alpha = (1 - soft((u - 0.56) / 0.44)) * soft(
                max((abs(x - 540) - 447) / 60, (y - 1630) / 125, (190 - y) / 100)
            )
            if alpha <= 0.005:
                continue
            w = size * (1 - 0.75 * soft(u))
            h = w * (0.18 + 0.5 * abs(math.cos(a * 0.82)))
            c, s = math.cos(a), math.sin(a)
            d.polygon(
                [
                    (x + dx * c - dy * s, y + dx * s + dy * c)
                    for dx, dy in [(-w, -h), (w, -h), (w, h), (-w, h)]
                ],
                ImageColor.getrgb(colors[k % 7]) + (round(255 * alpha),),
            )
