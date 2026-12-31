from seaside import *
import street_windows as scene
from functools import lru_cache


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


@lru_cache(None)
def text_mask(text, px, spacing):
    f = ImageFont.truetype(font, px)
    im = Image.new("L", (int(px * 1.25 * len(text)), int(px * 1.6)))
    pen = ImageDraw.Draw(im)
    x = px * 0.08
    for letter in text:
        pen.text((x, px * 0.14), letter, font=f, fill=255)
        x += f.getlength(letter) + spacing
    return im.crop(im.getbbox())


@lru_cache(None)
def plate(text, level):
    if level == 0:
        return text_mask(text, 680, 20 if text == "2026" else 46)
    return plate(text, level - 1).reduce(2)


def draw_volume(im, depth, idx, text, x, y, z, width, thick, face, alpha):
    _, px, py, pz, yaw, pitch, fy, *_ = scene.cam[idx]
    f = fy * H * 0.5
    dx, dz = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    ux, uz = face
    rx, rz = dx * uz - dz * ux, dx * ux + dz * uz
    cx, cz = dx * (z - pz) - dz * (x - px), dx * (x - px) + dz * (z - pz)
    if cz <= 0.55 or rx <= 0 or alpha < 0.001:
        return
    original = plate(text, 0)
    height = width * original.height / original.width
    sz = f * width / cz
    level = max(0, min(4, int(math.log2(original.width / sz))))
    glyph = plate(text, level)
    sw, sh = glyph.size
    cy = y - py

    def layer(off):
        a, b = cx - rz * off, cz + rx * off
        K = b * rx - a * rz
        if b <= 0.12 or K <= 0:
            return
        Xs = [W / 2 + f * (a + rx * v) / max(0.01, b + rz * v) for v in (-width / 2, width / 2)]
        Ys = [
            H / 2 - f * (cy + v) / max(0.01, b + rz * u)
            for u in (-width / 2, width / 2)
            for v in (-height / 2, height / 2)
        ]
        x0, x1 = max(0, int(min(Xs)) - 2), min(W, int(max(Xs)) + 3)
        y0, y1 = max(0, int(min(Ys)) - 2), min(H, int(max(Ys)) + 3)
        if x0 >= x1 or y0 >= y1:
            return
        X, Y = x0 - W / 2, y0 - H / 2
        D = f * rx - X * rz
        if abs(D) < 0.000001:
            return
        coeff = (
            (b / width - 0.5 * rz) * sw / D,
            0,
            (0.5 * D + (X * b - f * a) / width) * sw / D,
            -(0.5 + cy / height) * rz * sh / D,
            K * sh / (height * D),
            (0.5 + cy / height + Y * K / (height * D)) * sh,
            -rz / D,
            0,
        )
        mask = glyph.transform(
            (x1 - x0, y1 - y0), Image.Transform.PERSPECTIVE, coeff, Image.Resampling.BILINEAR
        )
        d = f * K / np.maximum(0.001, D - (np.arange(x1 - x0, dtype="float32") + 0.5) * rz)
        visibility = np.clip((depth[y0:y1, x0:x1] - d + 0.04) * 16, 0, 1)
        return (x0, y0, x1, y1), Image.fromarray(
            np.rint(np.asarray(mask) * visibility).astype("uint8")
        )

    front = layer(0)
    if front is None:
        return
    box, mask = front
    if not mask.getbbox():
        return
    # The edge and front are projected separately; the side stays visible when walking underneath.
    r = float(min(34, max(3, sz * 0.021)))
    pad = round(3 * r)
    x0, y0, x1, y1 = box
    matte = Image.new("L", (mask.width + 2 * pad, mask.height + 2 * pad))
    matte.paste(mask, (pad, pad + int(r * 0.48)))
    matte = matte.filter(ImageFilter.GaussianBlur(r * 0.82))
    im.paste(
        (13, 26, 34),
        (x0 - pad, y0 - pad, x1 + pad, y1 + pad),
        matte.point(lambda k: k * 0.54 * alpha),
    )
    from PIL import ImageChops

    sides = Image.new("L", (W, H))
    steps = max(2, min(48, math.ceil((0.8 + sz / f) * thick * f / cz)))
    for n in range(steps, 0, -1):
        sample = layer(n * thick / steps)
        if sample:
            bbox, slab = sample
            sides.paste(ImageChops.lighter(slab, sides.crop(bbox)), bbox)
    sidebox = sides.getbbox()
    if sidebox:
        im.paste((106, 155, 161), sidebox, sides.crop(sidebox).point(lambda k: k * alpha))
    # Soft warm sky light on the face
    colors = Image.new("RGB", (1, mask.height))
    colors.putdata(
        [
            (255 - round(13 * i / mask.height), 255 - round(6 * i / mask.height), 251)
            for i in range(mask.height)
        ]
    )
    im.paste(colors.resize(mask.size), box, mask.point(lambda k: k * alpha))


def street_titles(im, j, d):
    if j <= 159:
        draw_volume(im, d, j, "2026", -212.4, 68.55, 10.53, 5.7, 0.19, (0, 1), 1)
    if 300 <= j < 460:
        draw_volume(
            im, d, j, "感谢有你", -209.55, 67.65, -33.1, 4.35, 0.105, (1, 0), ease((j - 314) / 28)
        )


def address(im, j):
    if j < 468:
        return
    a = ease((j - 468) / 18)
    url = text_mask("motiquies.yuchan.moe", 216, 7)
    mask = url.resize((round(url.width / 4), round(url.height / 4)), Image.Resampling.LANCZOS)
    x, y = (W - mask.width) // 2, round(717 + 16 * (1 - a))
    im.paste((34, 60, 66), (x, y, x + mask.width, y + mask.height), mask.point(lambda v: v * a))
