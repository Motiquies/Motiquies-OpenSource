from motion_pair import soft
from PIL import ImageFilter
from film_paths import *
from PIL import ImageColor, ImageChops
from bisect import bisect_right

shots = [
    (0, "0-sea-mid"),
    (6, "2180-v-orbit"),
    (9.51, "1120-sea-walk"),
    (13.42, "1480-au-sweep"),
    (16.42, "2040-v-lake"),
    (19.42, "shore-west"),
    (22.725, "valley-heart"),
    (27, "880-s-rise"),
    (30.82, "1660-au-flow"),
    (33.22, "south-copper"),
    (35.62, "1740-au-works"),
    (38.62, "12680-au-hall"),
    (41.62, "south-over"),
    (45.22, "1920-north-machines"),
    (47.92, "niko-garden"),
    (50.04, "alt-560-valley-heart"),
    (54.5, "pink-lane"),
    (55.885, "front-two"),
    (59.19, "pre-one-wide"),
    (63.235, "bay-river"),
]
starts = [round(t * 60) for t, name in shots] + [4152]


@lru_cache(2)
def reel(j):
    path = root / (shots[j][1] + ".mp4")
    raw = sp.check_output(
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
            str(path),
            "-vf",
            "scale=320:320:force_original_aspect_ratio=increase,crop=320:320,format=gray,gblur=sigma=3.1",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    return np.frombuffer(raw, np.uint8).reshape(-1, 320, 320)


def sample(j, f):
    seq = reel(j)
    t = np.clip((f - starts[j] + 16) / (starts[j + 1] - starts[j] + 32), 0, 1)
    p = 0.22 * t + 0.78 * soft(t)
    x0 = 14 + 112 * (p if j % 2 else 1 - p)
    x = int(x0)
    q = t * (len(seq) - 1)
    n = int(q)
    a = seq[n, :, x : x + 181] * (1 - q + n) + seq[min(n + 1, len(seq) - 1), :, x : x + 181] * (
        q - n
    )
    return a[:, :-1] * (1 - x0 + x) + a[:, 1:] * (x0 - x)


y, x = np.mgrid[0:320, 0:180]
weight = 0.64 + 0.36 * np.minimum(1, ((y - 158) / 99) ** 2)
sheen = 11 * np.exp(-(((x * 0.55 + y - 100) / 42) ** 2)) + 7 * np.exp(
    -(((x * 0.7 + y - 310) / 35) ** 2)
)


def light(f):
    j = bisect_right(starts, f) - 1
    values = sample(j, f)
    if j and f < starts[j] + 16:
        t = soft((f - starts[j] + 16) / 32)
        values = sample(j - 1, f) * (1 - t) + values * t
    elif j + 1 < len(shots) and f >= starts[j + 1] - 16:
        t = soft((f - starts[j + 1] + 16) / 32)
        values = values * (1 - t) + sample(j + 1, f) * t
    return ((values - values.mean()) * 0.46 * weight + sheen - 3).clip(-45, 45)


@lru_cache(None)
def base(hexcode):
    return np.array(ImageColor.getrgb(hexcode), dtype=np.float32)


def tint(L, col):
    c = base(col)
    shade = L[:, :, None]
    scale = 0.7 if c.mean() > 235 else 0.87 if c.mean() < 120 else 1
    values = c + shade * scale * np.where(
        shade > 0, np.minimum(1.25, (266 - c) / 49), np.minimum(1.22, (c + 6) / 70)
    )
    return Image.fromarray(values.clip(0, 255).astype("uint8"))


def glass(f, prev, current, mask, fg, phase):
    lum = light(f)
    if -7 <= phase < 7:
        haze = soft((phase + 7) / 6) * (1 - soft((phase + 1) / 8))
        lift = soft((phase + 5) / 6) * (1 - soft((phase - 1) / 6))
        blur = Image.fromarray(np.uint8(100 + lum)).filter(ImageFilter.GaussianBlur(1.65 * haze))
        lum = (
            lum * (1 - 0.84 * haze)
            + (np.asarray(blur, dtype="float32") - 100) * 0.72 * haze
            + 4.5 * lift
        )
    b = tint(lum, current)
    if mask is not None:
        b = Image.composite(b, tint(lum, prev), mask.resize(b.size, Image.Resampling.BILINEAR))
    b = b.resize((1080, 1920), Image.Resampling.BILINEAR)
    b.paste(fg, mask=fg.getchannel("A"))
    return b
