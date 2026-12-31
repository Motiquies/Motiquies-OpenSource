"""Draw the dated inserts. The earlier long presentation is not required."""

from seaside import *
from functools import lru_cache

ink = (27, 48, 53)
teal = (3, 122, 125)


@lru_cache(None)
def face(sz):
    return ImageFont.truetype(font, sz)


def label(draw, txt, x, y, w, size, col):
    while draw.textlength(txt, font=face(size)) > w:
        size -= 1
    draw.text((x, y), txt, fill=col, font=face(size), anchor="lm")


entrances = {
    24: (-0.08, 0.58),
    8: (0.48, 0.68),
    31: (1.1, 0.68),
    40: (1.92, 0.70),
    22: (2.53, 0.72),
    41: (3.15, 0.66),
    11: (4.57, 0.70),
    4: (4.92, 0.56),
    28: (6.49, 0.76),
    26: (7.83, 0.67),
    36: (8.35, 0.65),
    14: (9.05, 0.55),
    13: (10.18, 0.60),
    15: (10.95, 0.6),
    42: (11.67, 0.7),
    18: (12.32, 0.67),
    50: (0.08, 0.58),
    51: (1.60, 0.62),
    52: (3.77, 0.60),
    53: (5.68, 0.63),
    54: (7.02, 0.6),
    55: (8.70, 0.62),
    56: (9.56, 0.60),
    57: (10.54, 0.63),
    58: (11.31, 0.54),
    59: (12.03, 0.63),
    60: (12.55, 0.66),
    61: (12.85, 0.64),
    62: (13.18, 0.60),
}


class Note:
    def __init__(self, tag, topic, detail=None):
        h = 366 if detail else 270
        self.shape = (2, h, 760, 3)
        self.card = Image.new("RGB", (760, h), (254, 254, 250))
        pen = ImageDraw.Draw(self.card)
        pen.rounded_rectangle((32, 51, 93, 60), 4, fill=(0, 168, 168))
        label(pen, tag, 118, 55, 609, 55, teal)
        label(pen, topic, 32, 178, 695, 97, ink)
        if detail:
            label(pen, detail, 36, 294, 685, 56, (49, 82, 87))

    def __len__(self):
        return 2

    def at(self, j, u):
        return self.card
