"""Optional local music credits. A separate, timestamped slate is supplied at finishing time.

The compositor edits complete, independently decodable H.264 groups. Unchanged
packets, chapter marks, the AAC track and the time base are verified before export.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import quiet

FPS = 60
WIDTH, HEIGHT = 1920, 1080


def read_sheet(path):
    """Accept display fields only. Paths and other operator metadata stay out of the viewer."""
    if not path:
        return {}
    sheet = json.loads(Path(path).read_text("utf-8-sig"))
    if not isinstance(sheet, dict) or not sheet:
        raise ValueError("No episodes in credit sheet")
    for key, rows in sheet.items():
        if not isinstance(rows, list) or not rows:
            raise ValueError("Empty playlist " + key)
        end = -1
        for row in rows:
            for field in ("title", "artist"):
                text = row[field]
                if not isinstance(text, str) or not text.strip() or not text.isprintable():
                    raise ValueError("Invalid credit text in " + key)
            if not 0 <= row["start"] <= row["show"] <= row["start"] + 2:
                raise ValueError("Credit is not at the cue in " + key)
            if row["show"] < end or not 3 <= row["seconds"] <= 9:
                raise ValueError("Overlapping or invalid credits in " + key)
            end = row["show"] + row["seconds"]
            x, y, width, height = row["safe"]
            if not all(type(v) is int for v in row["safe"]) or not (
                0 <= x < x + width <= WIDTH and 0 <= y < y + height <= HEIGHT
            ):
                raise ValueError("Credit falls outside the frame in " + key)
    return sheet


def check_edit(sheet, plan):
    """Require exactly one title per song, on the original cue, even for partial re-exports."""
    expected = {k: [frame(c["start"]) for c in entries] for k, entries in plan["cuts"].items() if entries}
    if plan.get("opening"):
        if "00" in expected:
            raise ValueError("The opening cannot have two sources")
        expected["00"] = [0]
    for key, playlist in sheet.items():
        if [frame(item["start"]) for item in playlist] != expected.get(key):
            raise ValueError("Music does not match the cue sheet in " + key)
    if set(sheet) != set(expected):
        raise ValueError("Missing songs in credit sheet")


def attach(rows, sheet):
    """Join only clean titles, artists and seek positions to the offline index."""
    if sheet and set(sheet) != {r["k"] for r in rows}:
        raise ValueError("One playlist is required per episode")
    for row in rows:
        credits = []
        for item in sheet.get(row["k"], []):
            if frame(item["show"] + item["seconds"]) > row["frames"]:
                raise ValueError("Credit outlasts the lesson")
            credits.append(dict(t=frame(item["start"]), title=item["title"], artist=item["artist"]))
        row["tracks"] = credits


def frame(value):
    return round(FPS * value)


def ease(value):
    u = min(1, max(0, value))
    return u * u * u * (10 + u * (6 * u - 15))


@dataclass(frozen=True)
class Zone:
    x: int
    y: int
    w: int
    h: int


class Label:
    """Small enamel record badge, with fixed text after the eased entrance."""

    def __init__(self, item):
        from pen import font, measure

        self.title, self.by = item["title"], item["artist"]
        self.mode = item.get("layout", "top")
        self.first = frame(item["show"])
        self.until = frame(item["show"] + item["seconds"])
        if self.mode not in ("top", "strip", "stack", "duo"):
            raise ValueError("Unknown credit layout")
        for text, weight in ((self.title, "Bold"), (self.by, "Medium")):
            if 0 in font(30, weight).textToGlyphs(text):
                raise ValueError("Font does not contain every character in " + text)
        stack = self.mode == "stack"
        strip = self.mode == "strip"
        self.height = 80 if stack else 64 if strip else 78
        self.zone = Zone(*item["safe"])
        if self.mode == "duo":
            # Separate the track and artist into two rows in the empty header gutter.
            # Do not shorten or hide any of the performers of a long ensemble credit.
            self.height = 70
            self.width = (self.zone.w-16) & ~1
            self.pad = 8
            self.left = 32
            self.title_size=next(s for s in range(29,20,-1) if measure(self.title,s,"Bold") < self.width-65)
            self.by_size=next(s for s in range(24,18,-1) if measure(self.by,s,"Medium") < self.width-18)
            self.roi=Zone(self.zone.x&~1,self.zone.y&~1,self.width+16,self.height+16)
            assert self.zone.w>=self.roi.w and self.zone.h>=self.roi.h
            return
        max_width = self.zone.w - 16
        self.left = 64 if strip or stack else 78
        for size in range(32 if strip or stack else 35, 24, -1):
            secondary = max(24, size - (6 if stack else 3))
            one = measure(self.title, size, "Bold")
            two = measure(self.by, secondary, "Medium")
            core = max(one, two) if stack else one + two + (34 if strip else 42)
            width = math.ceil((self.left + core + (17 if strip or stack else 24)) / 2) * 2
            if width <= max_width:
                break
        else:
            raise ValueError("Find a wider empty area for " + self.title)
        self.title_size = size
        self.by_size = secondary
        self.one = one
        self.width = width
        self.pad = 8
        h = self.height + 2 * self.pad
        w = self.width + 2 * self.pad
        x = self.zone.x + self.zone.w - w
        y = self.zone.y + (self.zone.h - h) // 2
        self.roi = Zone(x & ~1, y & ~1, w, h)
        if self.roi.x < self.zone.x or self.roi.y < self.zone.y:
            raise ValueError("Insufficient margin around " + self.title)

    def raster(self, i):
        """Return straight BGRA pixels for this small region, independent of the scene."""
        import numpy as np

        from pen import R, dot, paint, sk, tx, white

        dt = (i - self.first) / FPS
        left = (self.until - 1 - i) / FPS
        show = ease(dt / 0.48)
        hide = ease(left / 0.46)
        opacity = show * hide
        z = self.roi
        if opacity < 0.001:
            return np.zeros((z.h, z.w, 4), dtype=np.uint8)
        surface = sk.Surface(z.w, z.h)
        c = surface.getCanvas()
        c.clear(0)
        c.translate(self.pad, self.pad)
        w, h = self.width, self.height
        strip, stack = self.mode in ("strip","duo"), self.mode == "stack"
        # Stay entirely in the inspected rectangle, including the animation and shadow.
        c.translate(w, h * 0.5)
        c.scale(0.945 + 0.055 * opacity, 0.96 + 0.04 * opacity)
        c.translate(-w, -h * 0.5)
        rad = 19 if strip else 23
        bg = 0xFFE0F4F2 if strip else 0xFF114751
        title_color = 0xFF133F46 if strip else white
        by_color = 0xFF176664 if strip else 0xFFBFF3E8
        pale = 0xFF158779 if strip else 0xFF8BE2D0
        if not strip:
            for n in range(1, 6):
                c.drawRoundRect(R(-n, 3 - n, w + n * 2, h - 1 + n * 2), rad + n, rad + n, paint(0x07112D33))
        c.drawRoundRect(R(0, 0, w, h), rad, rad, paint(bg))
        mid = h / 2
        cx = self.left / 2 + 1
        r = 21 if strip or stack else 25
        if self.mode=="duo":
            from pen import measure
            mid=19
            r=12
            cx=w*.5-measure(self.title,self.title_size,"Bold")*.5-10
        dot(c, cx, mid, r, pale)
        dot(c, cx, mid, r - 2.6, bg)
        rotation = -52 + 70 * ease(dt / 1.35) + 6 * dt
        for ang in (rotation, rotation + 180):
            for line, angle in ((0.70, 48), (0.51, 28)):
                a = r * line
                c.drawArc(R(cx - a, mid - a, 2 * a, 2 * a), ang, angle, False, paint(pale, 1.45))
        dot(c, cx, mid, r * 0.32, pale)
        dot(c, cx, mid, r * 0.12, bg)
        if self.mode=="duo":
            tx(c,self.title,w*.5+12,28,self.title_size,title_color,"Bold","c")
            tx(c,self.by,w*.5,57,self.by_size,by_color,"Medium","c")
        elif stack:
            tx(c, self.title, self.left, 32, self.title_size, title_color, "Bold")
            tx(c, self.by, self.left, 65, self.by_size, by_color, "Medium")
        else:
            g = 17 if strip else 21
            sx = self.left + self.one + g
            c.drawLine(sx, mid - 12, sx, mid + 12, paint(0x6F25867D if strip else 0x7095D4CF, 1.4))
            tx(
                c,
                self.title,
                self.left,
                mid + self.title_size * 0.355,
                self.title_size,
                title_color,
                "Bold",
            )
            tx(c, self.by, sx + g, mid + self.by_size * 0.355, self.by_size, by_color, "Medium")
        data = surface.makeImageSnapshot().toarray(
            colorType=sk.ColorType.kBGRA_8888_ColorType, alphaType=sk.AlphaType.kUnpremul_AlphaType
        )
        if opacity < 1:
            data[:, :, 3] = np.rint(data[:, :, 3] * opacity).astype(np.uint8)
        return data


def ff(*args, stdin=None, here=None):
    return subprocess.check_output(
        ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror", *args],
        input=stdin,
        cwd=here,
    )


def describe(path):
    meta = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name,codec_type,avg_frame_rate,width,height,duration,nb_frames,start_pts,"
                "time_base,extradata_hash:chapter=start_time,end_time:chapter_tags=title",
                "-show_data_hash",
                "sha256",
                "-of",
                "json",
                path,
            ]
        )
    )
    video = next(i for i in meta["streams"] if i["codec_type"] == "video")
    if (video["codec_name"], video["width"], video["height"], video["avg_frame_rate"]) != (
        "h264",
        WIDTH,
        HEIGHT,
        "60/1",
    ):
        raise ValueError("Expected 1080p60 AVC chapter master")
    return video, meta["chapters"], [s for s in meta["streams"] if s["codec_type"] == "audio"]


def packets(path):
    """Compact per-packet SHA list. The input clock must have no missing display frames."""
    info, _, _ = describe(path)
    a, b = map(int, info["time_base"].split("/"))
    if b % (a * FPS):
        raise ValueError("Non-integral frames on this time base")
    delta = b // (a * FPS)
    source = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts,dts,flags,data_hash",
            "-show_data_hash",
            "sha256",
            "-of",
            "csv=p=0",
            path,
        ]
    ).decode("ascii")
    marks, checks, pts = [], [], []
    for n, line in enumerate(source.splitlines()):
        p, d, flags, dig = line.split(",")
        if int(d) != (n - 2) * delta or int(p) % delta:
            raise ValueError(f"Unexpected decoding clock at packet {n}")
        pts.append(int(p) // delta)
        if "K" in flags:
            if n != pts[-1]:
                raise ValueError("The source does not have closed groups")
            marks.append(n)
        checks.append((pts[-1], dig))
    if not marks or marks[0] or sorted(pts) != list(range(int(info["nb_frames"]))):
        raise ValueError("The input does not have an unbroken 60 fps presentation timeline")
    return marks + [len(pts)], checks


def schedule(boundaries, labels):
    """Return contiguous runs with frame-exact, keyframe-aligned edges."""
    result = []
    for label in labels:
        start = max(t for t in boundaries if t <= label.first)
        end = min(t for t in boundaries if t >= label.until)
        previous = result[-1][1] if result else 0
        if start < previous:
            raise ValueError("Too many credits in one group")
        if start > previous:
            result.append((previous, start, None))
        result.append((start, end, label))
    if result[-1][1] < boundaries[-1]:
        result.append((result[-1][1], boundaries[-1], None))
    return result


def over(group, result, start, end, label, opening):
    z = label.roi
    # Correctly interpret sRGB UI primaries without resampling the whole raster to RGB.
    graph = (
        "[0:v]settb=1/60,setpts=N[base];"
        "[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p,settb=1/60,setpts=N[tag];"
        f"[base][tag]overlay={z.x}:{z.y}:format=yuv420:shortest=1[v]"
    )
    args = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-xerror",
        "-n",
        "-threads",
        "2",
        "-i",
        group,
        "-f",
        "rawvideo",
        "-video_size",
        f"{z.w}x{z.h}",
        "-pixel_format",
        "bgra",
        "-framerate",
        "60",
        "-i",
        "pipe:0",
        "-filter_complex_threads",
        "1",
        "-filter_complex",
        graph,
        "-map",
        "[v]",
        "-map_metadata",
        "-1",
        "-map_chapters",
        "-1",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "veryfast",
        "-tune",
        "animation",
        "-crf",
        "16" if opening else "17",
        "-x264-params",
        f"zones=0,{end - start - 1},b=2.2",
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
        result,
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
        try:
            blank = bytes(z.h * z.w * 4)
            for j in range(start, end):
                data = label.raster(j) if label.first <= j < label.until else blank
                enc.stdin.write(data)
        finally:
            enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Failed to encode credit for " + label.title)


def audio_hash(path):
    return ff("-i", path, "-map", "0:a:0", "-c:a", "copy", "-f", "hash", "-").decode().strip()


def credit(source, target, sheet, key, *, high_quality=False):
    """Create a fresh episode with printed credits. Never overwrite a source or delivery."""
    source, target = source.resolve(), target.resolve()
    if target.exists() or target == source:
        raise FileExistsError(target)
    video, chapters, audio = describe(source)
    if len(audio) != 1 or int(video["start_pts"]) != 0:
        raise ValueError("Use a finished episode with one sound track")
    boundaries, before = packets(source)
    labels = [Label(row) for row in sheet[key]]
    plan = schedule(boundaries, labels)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="music-card-", dir=target.parent) as tmp:
        folder = Path(tmp)
        edges = [str(start) for start, _, _ in plan if start]
        if not edges:
            raise ValueError("Use this editor with full episodes, not an isolated shot")
        ff(
            "-i",
            source,
            "-map",
            "0:v:0",
            "-map_chapters",
            "-1",
            "-map_metadata",
            "-1",
            "-c:v",
            "copy",
            "-f",
            "segment",
            "-segment_frames",
            ",".join(edges),
            "-reset_timestamps",
            "1",
            "-segment_format",
            "mp4",
            "src%02d.mp4",
            here=folder,
        )
        index = ["ffconcat version 1.0"]
        for slot, (a, b, label) in enumerate(plan):
            part = folder / f"src{slot:02d}.mp4"
            if label:
                changed = folder / f"new{slot:02d}.mp4"
                over(part, changed, a, b, label, high_quality or key == "00")
                part = changed
            entry, _, _ = describe(part)
            if int(entry["nb_frames"]) != b - a:
                raise ValueError(f"Frame mismatch in {key} at {a}")
            if entry["extradata_hash"] != video["extradata_hash"]:
                raise ValueError(f"AVC header changed at {a}. Use the same encoder as for the master.")
            index.extend([f"file {part.name}", f"duration {(b - a) / FPS:.9f}"])
        (folder / "sequence.txt").write_text("\n".join(index) + "\n", encoding="ascii", newline="\n")
        stage = folder / "review.mp4"
        ff(
            "-f",
            "concat",
            "-safe",
            "1",
            "-auto_convert",
            "0",
            "-i",
            "sequence.txt",
            "-i",
            source,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "1",
            "-map_chapters",
            "1",
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            stage,
            here=folder,
        )
        v, chap, au = describe(stage)
        if v != video or chap != chapters or au != audio:
            raise ValueError("Timing, chapter or stream metadata changed")
        if audio_hash(stage) != audio_hash(source):
            raise ValueError("Audio no longer matches the approved mix")
        _, after = packets(stage)
        for start, end, label in plan:
            changed = before[start:end] != after[start:end]
            if changed != bool(label):
                raise ValueError(f"Packet mismatch at {start}")
        with stage.open("rb") as inp, target.open("xb") as out:
            shutil.copyfileobj(inp, out, 2**20)
    return {
        "key": key,
        "frames": len(before),
        "changedRanges": [[a, b] for a, b, label in plan if label],
        "labels": [[o.first, o.until, o.roi.__dict__] for o in labels],
    }


if __name__ == "__main__":
    from trail_plan import FILMS

    cli = argparse.ArgumentParser()
    cli.add_argument("source", type=Path, help="Master folder containing 分集 and 分集字幕")
    cli.add_argument("dest", type=Path, help="Fresh output folder")
    cli.add_argument("--credits", type=Path, required=True)
    cli.add_argument("--edit", type=Path, help="Also check every displayed start against the local edit")
    cli.add_argument("--episodes", nargs="+", choices=tuple(FILMS))
    args = cli.parse_args()
    sheet = read_sheet(args.credits)
    if args.edit:
        check_edit(sheet, json.loads(args.edit.read_text("utf-8-sig")))
    for key in args.episodes or FILMS:
        ep = FILMS[key]
        film = Path("分集") / ep.file.name
        sub = Path("分集字幕") / ep.sub.name
        if (args.dest / sub).exists():
            raise FileExistsError(args.dest / sub)
        info = credit(args.source / film, args.dest / film, sheet, key)
        (args.dest / sub).parent.mkdir(parents=True, exist_ok=True)
        with (args.source / sub).open("rb") as inp, (args.dest / sub).open("xb") as out:
            shutil.copyfileobj(inp, out)
        print(json.dumps(info, ensure_ascii=False), flush=True)
