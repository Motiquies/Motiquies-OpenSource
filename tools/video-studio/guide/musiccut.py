"""Music edits using only the supplied complete songs with independent nonmusical foley.
48 kHz, 60 fps, 800 samples per frame. No voice clips, network calls or song synthesis.
"""

import quiet
import os, sys, wave, subprocess as sp, json
from pathlib import Path
import numpy as np, soundfile as sf
from functools import lru_cache
from routes import T, G, TOTAL, PART
from welcome import F, aud, home, startbed, opening, curve
from controls import CONTACTS
from takes import PAGES
from dataclasses import dataclass

LIB = home
songs = {k: k + ".flac" for k in ("sax", "arc", "light", "star", "forest", "snow", "space")}
songs["riz"] = "riz.mp3"


def where_music(k):
    # Only these complete, explicitly supplied recordings can be used as music.
    return LIB / songs[k]


# Seconds at which the musical decay has finished. Do not include long silent padding.
RESOLVE = {
    "sax": 118.94,
    "arc": 181.32,
    "light": 269,
    "star": 188.64,
    "forest": 210.47,
    "space": 114.55,
    "riz": 156.84,
    "snow": 162.35,
}
CUES = [[("welcome-aac", 0, 0)]]


def gain(x, r=0.082, cap=0.835):
    rms = np.sqrt(np.mean(x * x, dtype=np.float64))
    pk = max(abs(x.min()), abs(x.max()))
    x *= min(cap / max(pk, 1e-4), r / max(rms, 1e-4))
    return x


def fade(x, fi=0.005, fo=0.015):
    # constant-power ramps at overlaps, full-length silence protection at hard joins
    if fi:
        n = min(len(x), round(fi * F))
        x[:n] *= np.sin(np.linspace(0, np.pi / 2, n, dtype="f"))[:, None]
    if fo:
        n = min(len(x), round(fo * F))
        x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n, dtype="f"))[:, None]
    return x


@lru_cache(1)
def foley():
    bl = aud(home / "paper.wav", 0, 7.37)
    taps = aud(home / "keys.wav", 0, 11.4)
    snips = {}
    for name, src, left, right in [
        ("tap", taps, 0.011, 0.445),
        ("click", taps, 1.901, 2.47),
        ("key", taps, 3.855, 4.36),
        ("type", taps, 5.52, 6.42),
        ("enter", taps, 7.27, 8.68),
        ("ready", taps, 9.89, 10.97),
        ("swish", bl, 0.01, 0.94),
        ("page", bl, 1.89, 2.78),
        ("brush", bl, 3.49, 4.42),
    ]:
        a = src[round(F * left) : round(F * right)].copy()
        a /= max(0.0001, np.max(np.abs(a)))
        fade(a, 0.009, 0.089)
        snips[name] = a
    return snips


def effects(dest, t, kind, amp=0.052):
    idx = round(t * F)
    if idx < 0 or idx >= len(dest):
        return
    src = foley()[kind][: len(dest) - idx]
    dest[idx : idx + len(src)] += src * amp


def dynamics(dest):
    # Gentle ceiling, peak and RMS inspection. Leave room for AAC.
    p = 0.0
    e = 0.0
    windows = []
    for k in range(0, len(dest), F * 3):
        x = dest[k : k + F * 3]
        np.tanh(x * 0.96, out=x)
        p = max(p, float(abs(x).max()))
        ms = float(np.mean(x * x, dtype=np.float64))
        e += ms * len(x)
        windows.append(round(10 * np.log10(ms + 1e-10), 2))
    assert np.isfinite(dest).all() and p < 0.97
    return dict(
        peak=round(p, 4),
        rmsDb=round(10 * np.log10(e / len(dest)), 2),
        floor=min(windows[1:-1]),
        ceiling=max(windows),
        windows=windows,
    )


def sources(dest, f, plan):
    times = [
        f.intimes[ts] * 800 if isinstance(ts, tuple) else round(F * ts) for stem, ts, fi, *_ in plan
    ] + [len(dest)]
    overlaps = [0] + [fi for stem, ts, fi, *_ in plan[1:]] + [2.76]
    meta = []
    for j, (name, ts, dissolve, *offset) in enumerate(plan):
        n = times[j + 1] - times[j] + (round(F * overlaps[j + 1]) if j + 1 < len(plan) else 0)
        assert n > 0
        p = times[j]
        start = offset[0] if offset else 0.0
        if name == "welcome-aac":
            assert n / F + 1 < 155
            from cadence import demo

            assert n == 4428 * 800
            x = opening(demo(cut=32.825 + 14 * 240 / 104, offset=29 * 240 / 104, dur=n / F)) * 1.31
        else:
            src = where_music(name)
            final = j + 1 == len(plan)
            if final and not offset:
                start = max(0, RESOLVE[name] - n / F)
            assert start >= 0 and start + n / F <= sf.info(src).duration + 0.1, (name, start, n / F)
            x = aud(src, start, n / F)
            if len(x) < n:
                assert n - len(x) < 0.1 * F
                fade(x, 0, 0.105)
                x = np.pad(x, ((0, n - len(x)), (0, 0)))
            gain(x, 0.078, 0.741)
            fade(x, max(0.34, dissolve), overlaps[j + 1])
        dest[p : p + len(x)] += x
        if name == "welcome-aac":
            meta.extend(
                [
                    ["welcome-aac", 0, 64.22008, 1.0],
                    ["welcome-aac", 64.13269, round(n / F, 5), 132.05577],
                ]
            )
        else:
            meta.append([name, round(p / F, 4), round((p + len(x)) / F, 4), start])
        del x
    return meta


def cue_sounds(dest, where, beats, last):
    for j, p in enumerate(beats):
        effects(dest, p - 0.22, ["swish", "page", "brush"][j % 3], 0.041 if j else 0.065)
    effects(dest, last + 0.61, "ready", 0.056)

    def add(key, idx, slip, kind="tap", level=0.056):
        if key not in where:
            return
        i = G[key[0]][key[1]]
        effects(dest, (where[key] + i.local[idx]) / 60 + slip, kind, level)

    from lessons import import_actions

    for (key, idx), (slip, kind) in import_actions.items():
        add(key, idx, slip, kind, 0.061)
    from continuity import GO, MOVES, timepos, change

    for address, (keys, point, verb, hint) in MOVES.items():
        ch, k, j, z = address
        if (ch, k) not in where:
            continue
        v = change(address)
        keys = keys.split()
        delay = v.start * G[ch][k].durs[j] / 60
        t = timepos(v, point)
        for ix, button in enumerate(keys):
            strike = delay + max(0.04, t - 0.36 * (len(keys) - 1 - ix))
            add(
                (ch, k),
                j,
                strike - 0.058,
                "tap" if button in ("double", "left", "right") else "key",
            )
            if button == "double":
                add((ch, k), j, strike - 0.218, "tap")
    for (ch, k, j, insert), (buttons, u, txt, hint) in CONTACTS.items():
        if (ch, k) in GO:
            continue
        key = (ch, k)
        if key not in where:
            continue
        lag = PAGES[key][j][insert].start * G[ch][k].durs[j] / 60
        L = buttons.split()
        for i, cap in enumerate(L):
            add(
                key,
                j,
                lag + max(0.12, u - 0.52 * (len(L) - 1 - i)) - 0.077,
                "tap" if cap in ("double", "left", "right") else "key",
            )
            if cap == "double":
                add(key, j, lag + u - 0.268, "tap")
    for idx, hit in [(0, 1.54), (0, 4.80), (0, 5.02), (1, 2.03)]:
        add((1, 9), idx, hit - 0.07, "tap", 0.083)
    for idx, hit in [(0, 1.24), (0, 2.93), (1, 0.35), (1, 0.99), (1, 3.18)]:
        add((1, 10), idx, hit - 0.062, "key", 0.068)
    for k, j, t, kind in [
        ((9, 1), 0, 5.30, "key"),
        ((9, 1), 1, 3.94, "key"),
        ((9, 1), 1, 5.24, "key"),
        ((9, 10), 0, 0.1, "key"),
        ((9, 10), 0, 2.16, "type"),
        ((9, 10), 1, 0.72, "key"),
        ((9, 11), 0, 2.64, "tap"),
        ((13, 15), 1, 2.88, "tap"),
        ((13, 16), 0, 0.16, "ready"),
        ((13, 16), 1, 1.31, "ready"),
        ((13, 19), 0, 1.35, "type"),
        ((13, 19), 1, 0.19, "enter"),
        ((13, 20), 0, 2.05, "type"),
        ((13, 20), 1, 0.15, "enter"),
        ((13, 21), 0, 1.05, "type"),
        ((13, 21), 1, 0.22, "enter"),
        ((13, 9), 0, 4.09, "tap"),
        ((13, 9), 1, 3.08, "click"),
    ]:
        add(k, j, t, kind, 0.052)
    add((11, 3), 0, 0.33, "ready")
    add((3, 15), 0, 3.22, "type")
    add((3, 16), 0, 1.08, "enter")
    add((3, 19), 0, 5.24, "ready")
    add((3, 1), 0, 2.05, "type")
    add((4, 21), 0, 1.15, "ready")
    add((6, 16), 0, 2.96, "click", 0.047)
    add((6, 16), 1, 1.97, "swish", 0.035)
    add((6, 28), 0, 0.85, "ready")
    add((5, 22), 0, 0.96, "ready")
    for it in (5, 6):
        add((8, it), 1, 3.18 if it == 5 else 3.66, "click")
        add((8, it), 2, 3.80 if it == 5 else 3.42, "tap")
        add((8, it), 3, 1.55 if it == 5 else 1.46, "tap")
        add((8, it), 3, 3.39 if it == 5 else 3.32, "ready")
    for item in (11, 13):
        add((8, item), 0, 1.39, "type", 0.041)
    for key in [(8, 2), (9, 4), (10, 4), (11, 13), (12, 7), (13, 15)]:
        add(key, 0, 1.56, "tap", 0.043)


def coda(a, t):
    # Real paper, brush and confirmation recordings. The final ring is left untouched.
    for lag, name, amp in (
        (0.86, "swish", 0.060),
        (1.18, "page", 0.029),
        (4.51, "swish", 0.080),
        (4.86, "brush", 0.045),
        (5.99, "ready", 0.045),
    ):
        effects(a, t + lag, name, amp)


def soundtrack(n):
    f = T[n]
    a = np.zeros((800 * f.length, 2), np.float32)
    from arrange import music_for

    plan = music_for(a, n) if n else sources(a, f, CUES[0])
    cue_sounds(
        a,
        f.intimes,
        (
            [16.33, 24.96, 34.3, 43.46, 52.71]
            if not n
            else [f.prelude / 60 + 0.33] + [x[0] / 60 for x in f.points]
        ),
        f.finish / 60,
    )
    coda(a, f.length / 60 - 10.1)
    if n == 0:
        effects(a, 17.36, "key", 0.063)
        effects(a, 17.82, "key", 0.056)
        effects(a, 22.62, "tap", 0.057)
        effects(a, 28.41, "swish", 0.068)
    assert all(q[0] in songs or q[0] == "welcome-aac" for q in plan)
    meter = dynamics(a)
    if meter["floor"] < -49:
        print(
            "check quiet at", [(k * 3, v) for k, v in enumerate(meter["windows"][:-1]) if v < -49]
        )
    name = "S" + f.key
    (PART / (name + ".json")).write_text(
        json.dumps(dict(music=plan, volume=meter), ensure_ascii=False, indent=2), "utf8"
    )
    tmp = PART / (name + "-swap.wav")
    sf.write(tmp, a, F, "PCM_24")
    os.replace(tmp, PART / (name + ".wav"))
    print(name, f.length, plan, meter["peak"], meter["rmsDb"], flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        soundtrack(int(n))
