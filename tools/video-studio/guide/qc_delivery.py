"""QC of shipped files, independent of wall time. Audio and video from final MP4 only."""

import quiet
from package_film import T, PART, cards, qa, tc
import subprocess as sp, json, re, os, sys, hashlib
from pathlib import Path
from musiccut import songs
from concurrent.futures import ThreadPoolExecutor


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def track(p):
    return (
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-i",
                p,
                "-map",
                "0:v:0",
                "-c",
                "copy",
                "-f",
                "hash",
                "-hash",
                "sha256",
                "-",
            ]
        )
        .decode()
        .strip()
    )


def run(f):
    tag = "S" + f.key
    file = f.file
    print(tag, qa(file, f.length, cards(f)[0], True), flush=True)
    _, subs, _ = cards(f)
    expect = "\n".join(
        z for i, (a, b, t) in enumerate(subs, 1) for z in [str(i), tc(a) + " --> " + tc(b), t, ""]
    )
    assert f.sub.read_text("utf-8-sig").strip() == expect.strip()
    mix = json.loads((PART / (tag + ".json")).read_text("utf8"))["music"]
    assert len(mix) >= 1 and all(u[0] in (songs if f.no else {"welcome-aac"}) for u in mix)
    args = [
        "ffmpeg",
        "-v",
        "info",
        "-nostdin",
        "-hide_banner",
        "-nostats",
        "-xerror",
        "-threads",
        "2",
        "-i",
        file,
        "-map",
        "0:a:0",
        "-filter_threads",
        "1",
        "-af",
        "silencedetect=noise=-53dB:d=1.2,ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ]
    proc = sp.run(args, capture_output=True, check=True)
    s = proc.stderr.decode("utf8", "replace")
    db = float(re.findall(r"[I]:\s+(-?[\d.]+) LUFS", s)[-1])
    pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", s)[-1])
    sil = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", s)]
    mid = [x for x in sil if 1.5 < x < (f.length / 60 - 4.9)]
    assert -25 < db < -13 and pk < -0.65, (tag, db, pk)
    h = track(file)
    prev = PART / (tag + ".mp4")
    if f.no and prev.exists():
        assert h == track(prev), tag
    info = dict(
        key=f.key,
        frames=f.length,
        chapters=len(cards(f)[0]),
        subtitles=len(subs),
        bytes=file.stat().st_size,
        sha256=sha(file),
        subsha=sha(f.sub),
        streamhash=h,
        lufs=db,
        truePeakDb=pk,
        midQuiet=mid,
        sourceAudio=mix,
    )
    Path(f"proof/verify-{f.key}.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=2), "utf8"
    )
    print(tag, db, pk, mid, flush=True)
    return info


if __name__ == "__main__":
    subset = [T[int(i)] for i in sys.argv[1:]] if sys.argv[1:] else T
    with ThreadPoolExecutor(max_workers=2) as pool:
        a = list(pool.map(run, subset))
    print(
        "Verified",
        len(a),
        "time",
        sum(f["frames"] for f in a) / 60,
        "size",
        sum(f["bytes"] for f in a),
        "chapters",
        sum(f["chapters"] for f in a),
        "lines",
        sum(f["subtitles"] for f in a),
    )
