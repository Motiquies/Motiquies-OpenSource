"""Seaside 2026 V8 — V23 paper stock, horizontal wave, original logo."""

import seaside_v4 as street
from seaside_v4 import *
from placement_v8 import layout, entrances, fit
import street_windows as track
from avenue_titles import text_mask
from functools import lru_cache
import motion_pair as pair
from placement_v8 import exit_at

cut = 900
outname = "Motiquies-Seaside-V8.mp4"
# V22 paper with the same specular streaks, edge shading and luminance response.
gy, gx = np.mgrid[:180, :320]
x = gx * 180 / 320
y = gy * 320 / 180
weight = 0.64 + 0.36 * np.minimum(1, ((y - 158) / 99) ** 2)
sheen = 11 * np.exp(-(((x * 0.55 + y - 100) / 42) ** 2)) + 7 * np.exp(
    -(((x * 0.7 + y - 310) / 35) ** 2)
)
c = np.array([247.0, 245.0, 252.0])


def paper(back, j):
    z = 1.085 + 0.065 * smooth(j / 60 / 16.4)
    w, h = W * 0.5 / z, H * 0.5 / z
    grey = (
        back.resize((320, 180), L, (W * 0.5 - w, H * 0.5 - h, W * 0.5 + w, H * 0.5 + h))
        .convert("L")
        .filter(
            ImageFilter.GaussianBlur(
                1.2 + 2.5 * pair.soft((j - 893) / 17) - 0.6 * pair.soft((j - 910) / 28)
            )
        )
    )
    a = np.asarray(grey, dtype="float32")
    shade = ((a - a.mean()) * 0.46 * weight + sheen - 3).clip(-45, 45)[:, :, None] * 0.70
    veil = 0.75 + 0.25 * pair.soft((j - 894) / 16)
    peak = pair.soft((j - 895) / 8) * (1 - pair.soft((j - 903) / 21))
    b = (
        c
        + peak * 3.5
        + shade
        * (1.65 - 0.65 * veil)
        / veil
        * np.where(shade > 0, np.minimum(1.25, (266 - c) / 49), np.minimum(1.22, (c + 6) / 70))
    )
    return Image.fromarray(b.clip(0, 255).astype("uint8")).resize((W, H), L)


def wave(delta):
    # The original V22 ellipse spans 2480 units across a 1080 x 1920 canvas.
    # Scale the rise by height and keep the same relative sag on a horizontal screen.
    t = (delta + 7) / 14
    top = H - (1982 / 1920) * H * pair.wave_ease(t) - H * 64 / 1920 * pair.soft(2 * t - 1)
    radius = W * 1240 / 1080
    xx = np.arange(W, dtype="float32") + 0.5 - W / 2
    edge = top + H * 1240 / 1920 * (1 - np.sqrt(1 - (xx / radius) ** 2))
    scale = 2.6
    alpha = np.clip((np.arange(H, dtype="float32")[:, None] + 0.5 - edge) / scale + 0.5, 0, 1)
    return Image.fromarray(np.rint(alpha * 255).astype("uint8"))


def compose(raw, j, mov):
    delta = j - cut
    if delta < 7:
        live = street.expose(raw, j / FPS)
        if delta <= -7:
            return live
    white = paper(raw, j)
    if delta >= 0:
        mark = pair.mark(min(93, delta), True)
        white.paste(mark, (418, 352), mark.getchannel("A"))
        if delta >= 72:
            mask = text_mask("motiquies.yuchan.moe", 216, 7)
            mask = mask.resize(
                (round(mask.width / 4), round(mask.height / 4)), Image.Resampling.LANCZOS
            )
            alpha = pair.soft((delta - 72) / 15)
            x0, y0 = (W - mask.width) // 2, 717
            white.paste(
                (25, 39, 67),
                (x0, y0, x0 + mask.width, y0 + mask.height),
                mask.point(lambda v: v * alpha),
            )
    if delta < 7:
        return Image.composite(white, live, wave(delta))
    return white


def titles(im, j, depth):
    # Keep the extrusion and perspective of the original title when the
    # camera walks under the cherry canopy. Size follows the world anchor.
    if j <= 318:
        draw_volume(im, depth, j, "2026", -212.4, 68.55, 10.53, 5.7, 0.19, (0, 1), 1)
    if 628 <= j < 907:
        _, px, py, pz, *_ = track.cam[j]
        s = 1 - 0.936 * ease((j - 717) / 30) * ease((836 - j) / 29)
        draw_volume(
            im,
            depth,
            j,
            "感谢有你",
            px + (-209.55 - px) * s,
            py + (67.65 - py) * s,
            pz + (-33.1 - pz) * s,
            4.35 * s,
            0.105 * s,
            (1, 0),
            pair.soft((j - 628) / 56),
        )


def build(preview=False):
    street.street_titles = titles
    init_windows(name, layout, 60, entrances, motion=pair, exit_times=exit_at)
    fit()
    yy, xx = np.ogrid[-1 : 1 : H * 1j, -1 : 1 : W * 1j]
    street.vignette = Image.fromarray(np.clip(54 * (xx**2 + yy**2) ** 1.25, 0, 150).astype("uint8"))
    start = 0
    base = stream("take/" + name + ".mp4", f"trim=start_frame={start},setpts=PTS-STARTPTS")
    mov = None
    samples = [
        25,
        61,
        81,
        101,
        141,
        169,
        195,
        239,
        279,
        300,
        334,
        363,
        392,
        417,
        437,
        460,
        480,
        506,
        521,
        543,
        563,
        581,
        599,
        619,
        638,
        661,
        684,
        707,
        733,
        764,
        788,
        811,
        830,
        850,
        868,
        891,
    ]
    if preview:
        sheet = Image.new("RGB", (1200, 2700))
    else:
        enc = sp.Popen(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-video_size",
                "1920x1080",
                "-framerate",
                "60",
                "-i",
                "-",
                "-an",
                "-vf",
                "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,noise=c0s=5:c0f=u:enable=gte(n\\,"
                + str(cut + 7 - start)
                + ")",
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-c:v",
                "libx264",
                "-threads",
                "2",
                "-filter_threads",
                "1",
                "-preset",
                "veryfast",
                "-crf",
                "15",
                "-movflags",
                "+faststart",
                outname,
            ],
            stdin=sp.PIPE,
        )
    for j in range(start, 1080):
        raw = frame(base, W, H)
        if preview and j not in samples:
            continue
        im = compose(raw, j, mov)
        if preview:
            k = samples.index(j)
            sheet.paste(
                im.resize((400, 225), Image.Resampling.LANCZOS), (k % 3 * 400, k // 3 * 225)
            )
        else:
            enc.stdin.write(im.tobytes())
            if j % 60 == 0:
                print("frame", j, flush=True)
    for obj in (base,):
        obj.stdout.read()
        assert obj.wait() == 0
    if preview:
        sheet.save("v8-proof.jpg", quality=95)
        return
    enc.stdin.close()
    assert enc.wait() == 0


if __name__ == "__main__":
    build("preview" in sys.argv)
