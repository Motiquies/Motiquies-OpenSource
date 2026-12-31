"""Cue sheet. The only time base is integer frames, 60 Hz."""

from pathlib import Path
from dataclasses import dataclass
import re, sys, json, math, os
from PIL import Image

ROOT = Path(__file__).resolve().parent
F = 60
PLAN = (
    json.loads((ROOT / "geometry.json").read_text("utf8"))
    if os.environ.get("MQ_PLAN_ONLY") == "1"
    else None
)
OUT = ROOT / "deliver"
OUT.mkdir(exist_ok=True)
roots = dict.fromkeys(
    ("pc", "win", "and", "site", "game", "new", "old", "faq", "map", "tab", "misc", "desk"),
    "stills",
)


def stamp(t):
    s = t // F
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"


def tc(t):
    return stamp(t) + ",%03d" % round(t % F * 1000 / F)


def float4(s):
    return tuple(map(float, s.split(",")))


def timing(text):  # Tuned for silent, first-time readers, with time to find a button.
    wc = sum(1 if ord(k) > 255 else 0.32 for k in text)
    return 6 * math.ceil(max(3.9, 0.74 + wc / 5.13) * 10)


@dataclass
class Cue:
    kind: str
    ch: int
    index: int
    art: str
    title: str
    keys: list
    sub: list
    file: str = ""
    style: str = ""
    crop: tuple = ()

    def __post_init__(self):
        self.art, _, fixed = self.art.partition("^")
        if self.art.startswith("*"):
            self.style = "art"
            self.fn, *self.params = self.art[1:].split("~")
        elif self.art:
            shot = self.art
            addr, _, sr = shot.partition("@")
            key, src = addr.split(":", 1)
            name = Path(roots[key]) / src
            if not name.suffix:
                name = name.with_suffix(".webp" if key == "map" else ".png")
            self.file = name.as_posix()
            self.style = key
            if PLAN is not None:
                wi, hi = PLAN[self.file]
            else:
                if not (ROOT / name).is_file():
                    raise FileNotFoundError(name)
                with Image.open(ROOT / name) as im:
                    wi, hi = im.size
            if key == "pc" and not sr:
                sr = "528,262,864,514"
            self.crop = float4(sr) if sr else (0, 0, wi, hi)
            x, y, w, h = self.crop
            assert w > 0 and h > 0 and x >= 0 and y >= 0 and x + w <= wi and y + h <= hi, (
                name,
                (wi, hi),
                self.crop,
            )
        self.durs = [timing(a) for a in self.sub]
        if self.kind in ("opener", "end"):
            self.durs = [960] if self.kind == "opener" else [507, 456]
        if self.kind == "ch":
            self.durs = [max(330, self.durs[0] + 15)]
        if self.kind == "step":
            if len(self.sub) == 1:
                self.durs[0] = max(self.durs[0], 383)
            self.durs[0] += 11
            self.durs[-1] += 9
        if fixed:
            self.durs = [int(t) for t in fixed.split(",")]
            assert len(self.durs) == len(self.sub) and min(self.durs) >= 4 * F
        self.frames = sum(self.durs)
        self.local = [sum(self.durs[:j]) for j in range(len(self.durs) + 1)]
        self.heading = self.title.lstrip("!?+")
        self.role = {"!": "注意", "?": "遇到问题", "+": "可选"}.get(self.title[:1], "")


def parse(name="script.txt"):
    items = [Cue("opener", 0, 0, "", "海滨启程", [], ["欢迎来到 Motiquies"])]
    ch = idx = 0
    for i, line in enumerate((ROOT / name).read_text("utf8").splitlines()):
        if not line.strip() or line.startswith("#"):
            continue
        parts = [s.strip() for s in line.split("|")]
        assert len(parts) == 4, (i + 1, line)
        a, b, d, e = parts
        if a.startswith("@"):
            ch += 1
            idx = 0
            items.append(Cue("ch", ch, idx, b, a[1:], [d], [e]))
        elif a == "END":
            items.append(Cue("end", ch, idx + 1, "", b, [d], e.split("~")))
        else:
            idx += 1
            items.append(Cue("step", ch, idx, a, b, d.split("~"), e.split("~")))
        items[-1].lineno = i + 1
    dur = 0
    chapters = {}
    for j, it in enumerate(items):
        it.start = dur
        it.globalidx = j
        dur += it.frames
        chapters.setdefault(it.ch, []).append(it)
    for g in chapters.values():
        for cue in g:
            cue.topic = g[0].title
            cue.nsteps = sum(t.kind == "step" for t in g)
    return items, chapters, dur


# END CUE READER
