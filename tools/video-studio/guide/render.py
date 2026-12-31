"""Baked chapter masters, no Internet access or game automation."""

import subprocess as sp, time, os, sys, re, math, hashlib, json
from shore import *
from cut import parse, stamp, OUT, tc
from functools import lru_cache
from PIL import Image
from pathlib import Path

partdir = ROOT / "parts"
fps = 60
SIZE = 1920 * 1080 * 4


def ff(cmd, **kwargs):
    return sp.Popen(["ffmpeg", "-nostdin", "-v", "error", "-hide_banner", *map(str, cmd)], **kwargs)


def probe(path, sel="nb_frames"):
    return (
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=" + sel,
                "-of",
                "csv=p=0",
                path,
            ]
        )
        .decode()
        .strip()
    )


def bind_dates(items, chapters):
    for item in items:

        def timepoint(m):
            idx = int(m[1])
            if idx not in chapters:
                return "00:00"
            a = chapters[idx][0].start // 60
            return "%02d:%02d" % (a // 60, a % 60)

        item.keys = [re.sub(r"\{([0-9]+)\}", timepoint, s) for s in item.keys]
        item.sub = [re.sub(r"\{([0-9]+)\}", timepoint, s) for s in item.sub]
    return items


def writer(dest, threads, crf="17", preset="veryfast"):
    return ff(
        [
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "bgra",
            "-video_size",
            "1920x1080",
            "-framerate",
            "60",
            "-i",
            "pipe:0",
            "-an",
            "-filter_threads",
            "1",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-vcodec",
            "libx264",
            "-threads",
            threads,
            "-preset",
            preset,
            "-tune",
            "animation",
            "-crf",
            crf,
            "-g",
            "120",
            "-color_range",
            "tv",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            dest,
        ],
        stdin=sp.PIPE,
        bufsize=SIZE * 2,
    )


def opening():
    dest = partdir / "C00.mp4"
    t = time.perf_counter()
    scene = InkOpening()
    out = writer(dest, 5, 16)
    b, s, c = surface()
    try:
        for i in range(960):
            scene(c, i)
            out.stdin.write(b.data)
    finally:
        out.stdin.close()
        scene.close()
    assert out.wait() == 0 and int(probe(dest)) == 960
    print(dest.name, round(time.perf_counter() - t, 2), flush=True)


if __name__ == "__main__" and sys.argv[1:] == ["open"]:
    opening()
    exit()


# BEGIN DIRECTOR
def flow(it, prev, section=False):
    # No editorial cut on an in-place scroll, change of annotation or travelling shot.
    k = (it.ch, it.index)
    if k == (1, 0):
        return ("match", 0)
    if k == (1, 1):
        return ("sketch", 34)
    from takes import PAGES

    if k in PAGES and (prev.ch, prev.index) in PAGES:
        a = PAGES[k][0][0]
        b = PAGES[(prev.ch, prev.index)][-1][-1]
        if a.name == b.name and abs(a.begin - b.end) < 2.0:
            return ("match", 0)
        return ("join", 10)
    if k in ((9, 1),):
        return ("open", 13)
    if section:
        return ("sketch", 39)
    if prev.file and it.file:
        if prev.file == it.file or k in (
            (3, 8),
            (4, 1),
            (4, 6),
            (4, 11),
            (5, 9),
            (5, 17),
            (6, 7),
            (6, 8),
            (8, 10),
            (8, 12),
            (9, 5),
            (9, 7),
        ):
            return ("match", 0)
        return ("open", 7)
    if it.kind == "end":
        return ("sketch", 39)
    if not it.file and not prev.file:
        if it.fn == prev.fn and it.fn in ("keys", "command", "ram", "book"):
            return ("join", 11)
        if k in (
            (1, 6),
            (1, 7),
            (2, 10),
            (2, 11),
            (5, 1),
            (6, 5),
            (7, 3),
            (8, 4),
            (8, 15),
            (9, 2),
            (11, 2),
            (12, 9),
            (13, 9),
        ):
            return ("leaf", 26)
        return ("join", 19)
    if it.file:
        return ("open", 12)
    return ("leaf", 26) if it.fn in ("keys", "command", "ram", "book") else ("join", 19)


def expose(c, b, how, tail, still, fr, length, num):
    if how in ("join", "open"):
        # Never dissolve two lines of type together. The cut advances in
        # whole pixels. On shorter shot changes the edge itself is invisible.
        from choreography import glide

        p = glide((fr + 1) / length)
        edge = round(W * p)
        if edge < W:
            b[:, edge:] = tail[:, edge:]
            if length >= 12 and edge > 0:
                line(c, (edge, 0), (edge, H), alpha(teal, 0.66 * math.sin(pi * p)), 3)
        return
    if how in ("sketch", "leaf"):
        a = herm(fr / length)
        x = -401 + 2740 * a
        up = -1 if (num % 2 and how == "leaf") else 1
        h = 334 if how == "sketch" else 164
        p = [
            (x - 134, -30),
            (x - h * up, 264, x + up * h, 511, x + 112, 746),
            (x + 132, 922, x + 65, 1110),
        ]
        c.save()
        c.clipPath(path([*p, (2600, 1120), (2600, -30)], True), True)
        pic(c, still, 0, 0, W, H)
        c.restore()
        curve(c, p, white, 21 if how == "sketch" else 14)
        curve(c, p, teal, 4)
        if how == "sketch":
            for j in (1, 2, 3):
                c.save()
                c.translate(-11 * j * (0.4 + 1.7 * math.sin(a * pi)), 0)
                curve(c, p, alpha(blue, 0.76 - j * 0.15), 3.8 - j * 0.64, 1, 0)
                c.restore()


def chapter(n, threads=3, logprefix="C", first=None, last=None):
    from director import Play

    partdir.mkdir(exist_ok=True)
    items, g, d = parse()
    bind_dates(items, g)
    name = logprefix + ("%02d" % n)
    tmp = partdir / (name + "-partial.mp4")
    dest = partdir / (name + ".mp4")
    scenes = g[n][first:last]
    clipstart = scenes[0].start
    log = (partdir / (name + ".txt")).open("w", encoding="utf8", buffering=1)
    start = time.monotonic()

    def report(m):
        print(m, file=log, flush=True)

    report("Start " + name + " " + str(len(scenes)))
    out = writer(tmp, threads)
    b, s, c = surface()
    tail = None
    still = None
    count = 0
    try:
        for ii, i in enumerate(scenes):
            t0 = time.monotonic()
            pl = Play(i, items, g)
            prev = pl.prev
            typ, N = flow(i, prev, not ii)
            if not ii and n > 1 and N:
                other = Play(prev, items, g)
                try:
                    other.draw(b, c, prev.frames - 1)
                finally:
                    other.close()
                tail = b.copy()
            if tail is not None and N and typ in ("sketch", "leaf"):
                still = native(tail, False)
            try:
                for j in range(i.frames):
                    pl.draw(b, c, j)
                    if j < N and tail is not None:
                        expose(c, b, typ, tail, still, j, N, i.globalidx)
                    out.stdin.write(b.data)
                    count += 1
            finally:
                pl.close()
            still = None
            tail = b.copy()
            dt = time.monotonic() - t0
            report(
                f"{n:02d}.{i.index:02d}   {i.frames:4d}f   {typ} {dt:.1f}s   {i.frames / dt:.1f}fps   / {count} rendered {time.monotonic() - start:.1f}s"
            )
    finally:
        out.stdin.close()
        rc = out.wait()
    assert rc == 0 and int(probe(tmp)) == count == sum(i.frames for i in scenes), name
    os.replace(tmp, dest)
    result = f"OK {dest.name} {count}f  {time.monotonic() - start:.1f}s"
    report(result)
    log.close()
    print(result, flush=True)


if __name__ == "__main__":
    for no in sys.argv[1:]:
        chapter(int(no), int(os.getenv("WORKERS", "3")))
# CHAPTER WRITER
