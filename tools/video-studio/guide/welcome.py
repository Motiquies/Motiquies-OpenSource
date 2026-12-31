"""The first 16s preview and master share this mix. User-supplied instrumental music with soft foley. No dialogue."""

from pathlib import Path
import os, wave
import subprocess as sp
import numpy as np

F = 48000
home = Path(os.environ.get("MQ_AUDIO", "../../audio"))
music = home / "welcome.aac"


def aud(p, start, n):
    data = sp.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-ss",
            str(start),
            "-i",
            str(p),
            "-t",
            str(n),
            "-ar",
            str(F),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(data, "<f4").reshape(-1, 2).copy()[: round(n * F)]


def curve(t, *points):
    a, b = np.transpose(points)
    s = np.interp(t, a, np.arange(len(a)))
    lo = np.minimum(s.astype(int), len(a) - 2)
    u = np.clip(s - lo, 0, 1)
    return (b[lo] + (b[lo + 1] - b[lo]) * (u * u * (3 - 2 * u))).astype("f")[:, None]


def opening(a):
    # Real foley of pen, cloth and paper.
    s = aud(home / "paper.wav", 0, 7.43)
    for x, b, e, m in [
        (0.055, 0.04, 0.91, 3.58),
        (1.45, 1.95, 2.59, 2.66),
        (3.19, 3.5, 4.45, 2.50),
        (11.57, 5.26, 5.98, 3.2),
        (13.75, 1.85, 2.52, 4.3),
        (14.93, 0.06, 0.95, 3.7),
    ]:
        z = s[round(b * F) : round(e * F)].copy()
        z *= curve(np.arange(len(z)) / F, (0, 0), (0.04, 1), (e - b - 0.05, 1), (e - b, 0))
        j = round(x * F)
        a[j : j + len(z)] += z * m
    return a


def startbed(n=16.0):
    assert n <= 151.95
    a = aud(music, 1, n)
    assert len(a) == round(n * F), (len(a), round(n * F))
    for j in range(0, len(a), F * 8):
        b = a[j : j + 8 * F]
        t = (np.arange(len(b)) + j) / F
        b *= curve(
            t,
            (0.0, 0),
            (0.26, 0.67),
            (6.46, 0.69),
            (7.25, 0.67),
            (9.20, 0.67),
            (10.17, 0.7),
            (15.5, 0.70),
            (22.18, 0.56),
            (146, 0.56),
            (151.94, 0),
        )
    return a


if __name__ == "__main__":
    a = opening(startbed())
    a[-F:] *= curve(np.arange(F) / F, (0.0, 1), (1.0, 0))
    path = "Motiquies-Opening-Instrumental.mp4"
    print(np.abs(a).max(), (a**2).mean() ** 0.5)
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-i",
            "parts/C00.mp4",
            "-f",
            "f32le",
            "-ar",
            str(F),
            "-ac",
            "2",
            "-i",
            "-",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "faststart",
            path,
        ],
        input=a.astype("<f4").tobytes(),
        check=True,
    )
