"""One song at a time. Fade only during real commercial stems' phrase ends.
No material is downloaded, re-played from notation, or composed. All inputs are supplied recordings.
"""

from pathlib import Path
import numpy as np
import subprocess as sp
import json

SR = 12000
R = 50


def features(k):
    from musiccut import where_music

    p = where_music(k)
    print("analyse", k, flush=True)
    audio = np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-i",
                str(p),
                "-ac",
                "1",
                "-ar",
                str(SR),
                "-f",
                "f32le",
                "-",
            ]
        ),
        "<f4",
    )
    a = audio[: len(audio) // (SR // R) * (SR // R)].reshape(-1, SR // R)
    db = 10 * np.log10(1e-12 + (a * a).mean(axis=1))

    def smooth(y, d):
        n = round(d * R)
        h = np.hanning(n * 2 + 1)
        h /= h.sum()
        return np.convolve(np.pad(y, (n, n), "edge"), h, "valid")

    base = np.percentile(db, 68)
    env = smooth(db, 0.18)
    short = smooth(db, 0.50)
    long = smooth(np.clip(db, base - 26, base + 9), 2.5)
    rises = np.diff(env, prepend=env[0])
    return base, env, short, long, rises


def scan():
    from musiccut import songs, RESOLVE

    data = {}
    for k in songs:
        ref, y, s, l, rises = features(k)
        good = np.flatnonzero(y > ref - 33)
        d = len(y) / R
        t0 = max(0, good[0] / R - 0.06)
        t1 = min(d - 0.02, good[-1] / R + 0.23)
        print(k, "%.2f..%.2f at %.1f" % (t0, t1, ref), flush=True)
        data[k] = dict(left=t0, right=t1, ref=float(ref))
        for label, field in [("env", y), ("short", s), ("long", l), ("slope", rises)]:
            data[k][label] = [round(float(u), 3) for u in field]
    Path("proof/levels-src.json").write_text(json.dumps(data, separators=(",", ":")), "utf8")


if __name__ == "__main__":
    scan()
