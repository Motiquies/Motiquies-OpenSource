from PIL import Image, ImageDraw
from functools import lru_cache

ink = "#22324a"
muted = "#49647a"
accent = "#007575"
colors = ["#0a9c99", "#506ab5", "#d68342"]


@lru_cache(4)
def layout(desc, font):
    n, fmt = desc
    kind, data = fmt.split(":", 1)
    a = Image.new("RGBA", (928, 520))
    d = ImageDraw.Draw(a)
    d.rounded_rectangle(
        (1, 1, 926, 518), radius=37, fill=(255, 255, 255, 216), outline="white", width=3
    )

    def txt(x, y, text, size, color=ink, w=845):
        ft = font(min(size, int(w * 100 / max(1, font(100).getlength(text)))))
        l, u, r, b = d.textbbox((0, 0), text, font=ft)
        d.text((x - (l + r) / 2, y - (u + b) / 2), text, font=ft, fill=color)

    txt(464, 90, n, 52)
    d.line((44, 165, 884, 165), fill="#bbd2d7", width=2)
    parts = data.split("/")
    if kind == "pair":
        d.line((464, 214, 464, 466), fill="#bbd2d7", width=2)
        for i, x in enumerate([241, 687]):
            txt(x, 265, parts[i * 2], 43, muted, 384)
            txt(x, 383, parts[i * 2 + 1], 68, accent, 382)
    if kind == "code":
        txt(464, 254, parts[0], 44, muted)
        txt(464, 380, parts[1], 82, accent)
    if kind == "flow":
        for i, part in enumerate(parts):
            x = 164 + 300 * i
            txt(x, 256, "0" + str(i + 1), 46, accent)
            txt(x, 376, part, 53, ink, 255)
            if i < 2:
                d.line(
                    [(303 + i * 300, 315), (321 + i * 300, 337), (303 + i * 300, 359)],
                    fill=muted,
                    width=5,
                )
    if kind == "bar":
        for i, part in enumerate(parts):
            key, val = part.split(",")
            x = round(464 + ((i + 0.5) / len(parts) - 0.5) * 854)
            txt(x, 250, key, 44, muted)
            txt(x, 341, val, 77, colors[i])
        d.rounded_rectangle((48, 420, 880, 454), 16, fill="#dfe8ee")
    return a


def panel(row, t, font):
    a = layout(tuple(row[2:]), font)
    kind, data = row[3].split(":", 1)
    if kind not in ("bar", "flow"):
        return a
    a = a.copy()
    d = ImageDraw.Draw(a)
    u = min(1, max(0, (t + 0.03) / 0.84))
    u = 1 - (1 - u) ** 3
    if kind == "bar":
        vals = [int(k.split(",")[1]) for k in data.split("/")]
        for i, v in enumerate(vals):
            x = 48 + round(832 * sum(vals[:i]) / sum(vals))
            y = 48 + round(832 * sum(vals[: i + 1]) / sum(vals))
            end = min(y, 48 + round(832 * u))
            if end > x + 4:
                d.rounded_rectangle(
                    (x, 420, end - 4, 454), radius=min(10, (end - x - 4) // 2), fill=colors[i]
                )
    else:
        d.rounded_rectangle((48, 454, 880, 461), radius=3, fill="#dce9eb")
        d.rounded_rectangle((48, 454, 51 + 829 * u, 461), radius=3, fill=accent)
    return a
