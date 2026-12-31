"""Frame based chapter navigation, Chinese subtitles, MP4 delivery and playback checks."""

import quiet
from routes import *
from pathlib import Path
import subprocess as sp, json, sys, os
import numpy as np, soundfile as sf


def esc(s):
    return s.replace("\\", "\\\\").replace("#", "\\#").replace(";", "\\;").replace("=", "\\=")


def cards(f):
    meta = []
    subs = []
    index = []

    def insert(p, q, title, text, tag=""):
        meta.append((p, title))
        subs.append((p + 12, q - 6, text))
        index.append(dict(title=title, tag=tag, t=p, e=q, caps=[(p + 12, q - 6, text)]))

    if f.no == 0:
        from overture import listing

        return listing()
    head = f.premise
    insert(f.prelude, f.totalintro, "分集总目录" if not f.no else "本集索引", head)
    for k in f.path:
        it = scaled(G[k[0]][k[1]], f.no)
        p = f.intimes[k]
        title = it.heading
        meta.append((p, title))
        caps = []
        for s, msg in enumerate(it.sub):
            a = p + it.local[s] + (1 if s else 12)
            end = p + it.local[s + 1] - 1
            caps.append((a, end, msg))
            subs.append((a, end, msg))
        index.append(dict(title=title, t=p, e=p + it.frames, tag=it.role, caps=caps))
    from returning import captions

    extra = [(f.finish + p, f.finish + q, text) for p, q, text in captions(f.no)]
    meta.append((f.finish, "接下来可以看"))
    subs.extend(extra)
    index.append(dict(title="接下来可以看", tag="下一集", t=f.finish, e=f.length, caps=extra))
    return meta, subs, index


def write_notes(f):
    meta, subs, index = cards(f)
    txt = [
        ";FFMETADATA1",
        "title=" + esc("动静交映入门指南 " + f.key + " · " + f.title),
        "artist=Motiquies",
        "comment=" + esc("3.5.0 · " + f.lead),
    ]
    for (p, s), (q, _) in zip(meta, meta[1:] + [(f.length, "")]):
        assert q > p
        txt += ["[CHAPTER]", "TIMEBASE=1/60", "START=" + str(p), "END=" + str(q), "title=" + esc(s)]
    m = PART / ("chapters" + f.key + ".txt")
    m.write_text("\n".join(txt) + "\n", "utf-8", newline="\n")
    srt = []
    prev = -1
    for no, (p, q, text) in enumerate(subs, 1):
        assert q > p >= prev and q <= f.length and text
        srt.extend([str(no), tc(p) + " --> " + tc(q), text, ""])
        prev = q
    f.sub.write_text("\n".join(srt) + "\n", "utf-8-sig", newline="\r\n")
    return m, index


def probe(path):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-show_chapters",
                "-of",
                "json",
                path,
            ]
        )
    )


def qa(path, frames, meta, all_packets=False):
    v = probe(path)
    vid, aud = v["streams"][:2]
    assert (vid["width"], vid["height"]) == (1920, 1080)
    assert vid["codec_name"] == "h264" and vid["pix_fmt"] == "yuv420p"
    assert vid["avg_frame_rate"] == "60/1" and int(vid["nb_frames"]) == frames, (
        path,
        vid["avg_frame_rate"],
        vid["nb_frames"],
        frames,
    )
    assert aud["codec_name"] == "aac" and aud["channels"] == 2 and aud["sample_rate"] == "48000"
    assert (
        abs(float(aud["duration"]) - frames / 60) < 0.025
        and abs(float(vid["duration"]) - frames / 60) < 0.002
    )
    assert len(meta) == len(v["chapters"])
    for (a, x), ch in zip(meta, v["chapters"]):
        assert ch["tags"]["title"] == x and abs(float(ch["start_time"]) * 60 - a) < 0.10
    if all_packets:
        r = sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "packet=pts_time",
                "-of",
                "csv=p=0",
                path,
            ]
        )
        points = np.fromstring(r, dtype="f8", sep="\n")
        assert len(points) == frames and np.array_equal(
            np.rint(np.sort(points) * 60), np.arange(frames)
        )
    return f"{frames}f | {frames / 60:.2f}s | {len(meta)} chapters | {path.stat().st_size / 1e6:.1f} MB"


def package(f, check=True):
    tag = "S" + f.key
    v = PART / (tag + ".mp4")
    w = PART / (tag + ".wav")
    m, index = write_notes(f)
    assert v.exists() and w.exists(), (v, w)
    assert sf.info(w).frames == 800 * f.length
    temp = PART / (tag + "-mux.mp4")
    video = ["-i", v]
    if not f.no:
        concat = PART / "opening.ffconcat"
        concat.write_text(
            "ffconcat version 1.0\nfile ../C00.mp4\nduration 16.0\nfile S00.mp4\n",
            "ascii",
            newline="\n",
        )
        video = ["-f", "concat", "-safe", "0", "-i", concat]
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-y",
            *video,
            "-i",
            w,
            "-f",
            "ffmetadata",
            "-i",
            m,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_chapters",
            "2",
            "-map_metadata",
            "2",
            "-metadata:s:a:0",
            "title=配乐与操作音效",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-threads",
            "1",
            "-b:a",
            "224k",
            "-movflags",
            "+faststart",
            temp,
        ],
        check=True,
    )
    actual = qa(temp, f.length, cards(f)[0], check)
    os.replace(temp, f.file)
    print(f.file, actual, flush=True)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        if k == "notes":
            for f in T:
                write_notes(f)
        elif k == "ready":
            for f in T:
                v = PART / ("S" + f.key + ".mp4")
                a = v.with_suffix(".wav")
                if (
                    v.exists()
                    and a.exists()
                    and (
                        not f.file.exists()
                        or f.file.stat().st_mtime < max(v.stat().st_mtime, a.stat().st_mtime)
                    )
                ):
                    package(f)
        elif k == "verify":
            for f in T:
                print(f.file, qa(f.file, f.length, cards(f)[0], True), flush=True)
        else:
            package(T[int(k)])
