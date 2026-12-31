"""Mux a silent episode with chapter marks, and export Simplified Chinese subtitles."""

import sys
import json
import subprocess as sp
from fractions import Fraction
from pathlib import Path
from package_film import T, PART, write_notes, cards


def pack(key):
    f = next((item for item in T if item.key == key), None)
    if f is None:
        raise ValueError("Use the public episode ID, e.g. 00, 01A or 02B")
    segment = PART / ("S" + key + ".mp4")
    movie = f.file.with_name(f.file.stem + ".silent.mp4")
    sources = [segment] if f.no else [Path("parts/C00.mp4"), segment]
    if movie.exists():
        raise FileExistsError(movie)
    if any(not p.is_file() for p in sources):
        raise FileNotFoundError("Render picture first: " + ", ".join(map(str, sources)))
    meta, items = write_notes(f)
    if not f.no:
        concat = PART / "opening.ffconcat"
        concat.write_text(
            "ffconcat version 1.0\nfile ../C00.mp4\nduration 16.0\nfile S00.mp4\n",
            "ascii",
            newline="\n",
        )
        video = ["-f", "concat", "-safe", "0", "-i", concat]
    else:
        video = ["-i", segment]
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-n",
            *video,
            "-f",
            "ffmetadata",
            "-i",
            meta,
            "-map",
            "0:v:0",
            "-an",
            "-map_chapters",
            "1",
            "-map_metadata",
            "1",
            "-c:v",
            "copy",
            "-movflags",
            "+faststart",
            movie,
        ],
        check=True,
    )
    data = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-of",
                "json",
                "-show_entries",
                "stream=codec_type,width,height,time_base,avg_frame_rate,nb_frames:chapter=start_time",
                movie,
            ]
        )
    )
    streams = data["streams"]
    assert not any(s["codec_type"] == "audio" for s in streams)
    (v,) = [s for s in streams if s["codec_type"] == "video"]
    assert (v["width"], v["height"], int(v["nb_frames"]), v["avg_frame_rate"]) == (
        1920,
        1080,
        f.length,
        "60/1",
    )
    frames = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-of",
                "json",
                "-select_streams",
                "v:0",
                "-show_entries",
                "packet=pts",
                movie,
            ]
        )
    )["packets"]
    times = sorted(r["pts"] for r in frames)
    assert len(times) == f.length
    assert all(x * Fraction(v["time_base"]) * 60 == i for i, x in enumerate(times))
    starts = [round(float(row["start_time"]) * 60) for row in data["chapters"]]
    if starts != [start for start, label in cards(f)[0]]:
        raise ValueError("Chapter boundaries changed")
    print(movie, len(times), "frames", len(items), "chapters", f.sub)


if __name__ == "__main__":
    if len(sys.argv) < 2 or not __debug__:
        raise SystemExit("Use python -B silent.py 00 (without -O)")
    for key in sys.argv[1:]:
        pack(key)
