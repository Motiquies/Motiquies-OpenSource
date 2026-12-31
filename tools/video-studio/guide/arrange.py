"""Cut the eight locally supplied stereo masters at real phrase breaks.
The cut list uses 60 Hz picture frames and 48 kHz stereo PCM. No music generators,
tracks from the web, copied notes, extra beats or repeated sub-loops."""

import quiet, json, subprocess as sp, re, math
from pathlib import Path
from functools import lru_cache
import numpy as np, soundfile as sf
from scipy import signal

F = 48000
MUSIC = {
    1: "space arc",
    2: "riz forest snow",
    3: "light",
    4: "star space",
    5: "snow riz",
    6: "arc star space",
    7: "light forest riz",
    8: "star sax",
    9: "forest riz",
    10: "snow star space",
    11: "sax light",
    12: "arc forest",
    13: "space snow star",
    14: "forest star riz light",
    15: "snow light forest",
}
# Remove only silent pre-roll and the very quiet end of resolved cadences.
# Per-master sample offsets checked in proof/levels-src.json.
CROP = {
    "space": (1.45, 113.27),
    "arc": (9.23, 178.82),
    "sax": (0.84, 118.90),
    "riz": (0, 156.56),
    "light": (0, 268.99),
    "star": (0.91, 186.65),
    "snow": (7.66, 161.72),
    "forest": (1.83, 210.01),
}


@lru_cache(1)
def features():
    src = Path("proof/levels-src.json")
    if not src.exists():
        from join_cues import scan

        scan()
    data = json.loads(src.read_text())
    for k in MUSIC:
        for q in MUSIC[k].split():
            assert q in data
    return data


def level(k, t, scale="short"):
    m = features()[k]
    return np.interp(t * 50, np.arange(len(m[scale])), m[scale]) - m["ref"]


def quality(k, pos, ov, outward):
    """Score a possible entry/exit by contrasting the join with the surrounding phrase."""
    L, R = CROP[k]
    trim = R - pos if outward else pos - L
    test = pos - ov * 0.48 if outward else pos + ov * 0.46
    near = level(k, test)
    peak = level(k, test, "env")
    above = level(k, pos - ov - 1.3 if outward else pos + ov + 1.3, "long")
    depth = np.clip(near - above, -15, 5) * 0.31 + np.clip(peak - near, -6, 5) * 0.22
    edge = np.clip(near, -14, 7) * 0.24
    stable = np.clip(-16 - above, 0, 25) * 0.75
    # Favor a real tail. If the cue stays too quiet for too long, favor an earlier transition.
    dur = 0.82 * np.square(trim / (R - L) * 2)
    penalty = np.where(trim < 0.08, -2.6 if outward else -1.9, np.where(trim < 3, 0.85, 0.15))
    return depth + edge + stable + dur + penalty


@lru_cache(22)
def plan(no):
    from routes import T

    f = T[no]
    L = f.length
    names = MUSIC[no].split()
    assert len(set(names)) == len(names)
    a, b = np.transpose(np.rint(np.array([CROP[k] for k in names]) * 60).astype(int))
    if len(names) == 1:
        assert b[0] - a[0] >= L
        return [(names[0], 0, L, int(b[0] - L), 0)]
    m = len(names)
    excess = int(sum(b - a) - L)
    # Fade through the first quiet passage, not a rhythmically unrelated second drum line.
    overlaps = np.array([round(60 * (4.58 if no not in (7, 15) else 3.92))] * (m - 1))
    if overlaps.sum() > excess:
        overlaps[:] = int((excess - 5) / (m - 1))
    budget = int(excess - overlaps.sum())
    assert budget >= 0 and overlaps.min() > 108
    cue = np.array([p[0] for p in f.points] + list(f.intimes.values()))
    needed = np.zeros((m, 2), dtype=int)

    def choices(i, amount, prior):
        ov = overlaps[i]
        name1, name2 = names[i : i + 2]
        tt = np.arange(0, amount + 1, 3)
        tt = np.unique(np.r_[tt, amount])
        left = (b[i] - tt) / 60
        rt = (a[i + 1] + amount - tt) / 60
        if i > 0:
            left_guard = needed[i, 0]
        else:
            left_guard = 0
        ok = (b[i] - tt - a[i] - left_guard >= 0.49 * (b[i] - a[i])) & (
            (b[i + 1] - a[i + 1]) - amount + tt >= 0.51 * (b[i + 1] - a[i + 1])
        )
        cost = quality(name1, left, ov / 60, True) + quality(name2, rt, ov / 60, False)
        t1 = left - ov / 120
        t2 = rt + ov / 120
        u = level(name1, t1)
        v = level(name2, t2)
        # Both prominent at once sounds like a splice. Both silent sounds like a playback failure.
        cost += (
            np.maximum(np.minimum(u, v) + 5, 0) * 0.79
            + np.clip(-18 - np.maximum(u, v), 0, 40) * 0.85
        )
        at = sum((b - a)[: i + 1]) - prior - sum(overlaps[:i]) - tt - ov * 0.5
        delta = np.min(abs(at[:, None] - cue[None, :]), axis=1) / 60.0
        cost += np.minimum(delta / 1.6, 2.3) - 1.25 * np.exp(-np.square(delta / 0.83))
        # Separate accents when music changes around a chapter boundary.
        cost += np.minimum(abs(amount - budget / (m - 1)) / 2000, 2)
        cost[~ok] = 1e8
        j = np.argmin(cost)
        return float(cost[j]), int(tt[j]), amount - int(tt[j])

    if m == 2:
        budgets = [budget]
    else:
        # Coarse grid, refine each head/tail split on a 3-frame grid.
        best = (np.inf, None)
        for j in np.unique(np.r_[0, np.arange(0, budget + 1, 16), budget]):
            sc, out0, in1 = choices(0, j, 0)
            needed[1, 0] = in1
            sc2, _, _ = choices(1, budget - j, j)
            if sc + sc2 < best[0]:
                best = (sc + sc2, int(j))
        budgets = [best[1], budget - best[1]]
    prior = 0
    for i, amount in enumerate(budgets):
        score, drop, skip = choices(i, amount, prior)
        assert score < 1e6
        needed[i, 1] = drop
        needed[i + 1, 0] = skip
        prior += amount
    result = []
    t = 0
    for i, k in enumerate(names):
        start = int(a[i] + needed[i, 0])
        end = int(b[i] - needed[i, 1])
        ov = 0 if not i else int(overlaps[i - 1])
        t -= ov
        result.append((k, int(t), int(t + end - start), start, ov))
        t += end - start
    assert t == L
    return result


def report():
    from routes import T

    for n in MUSIC:
        print(
            T[n].key,
            "  ".join(
                "%s %.1f–%.1f @%.1f" % (name, start / 60, (start + q - p) / 60, p / 60)
                for name, p, q, start, ov in plan(n)
            ),
        )


if __name__ == "__main__":
    report()


def load_track(k, p, count):
    from musiccut import where_music

    f = where_music(k)
    # SoundFile decodes even the last independent FLAC block of Arc.
    with sf.SoundFile(f) as h:
        rate = h.samplerate
        at = round(rate * p / F)
        until = round(rate * (p + count) / F) + 4
        assert at >= 0 and until <= len(h) + 5
        if k == "arc":
            y = h.read(until, dtype="float32", always_2d=True)[at:].copy()
        else:
            h.seek(at)
            y = h.read(until - at, dtype="float32", always_2d=True)
    assert len(y) > 48000 and y.shape[1] in (1, 2) and np.isfinite(y).all()
    if rate != F:
        gcd = math.gcd(rate, F)
        y = signal.resample_poly(y, F // gcd, rate // gcd, axis=0, window=("kaiser", 8.3))
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    assert len(y) >= count and np.isfinite(y).all(), (f, len(y), count)
    return np.ascontiguousarray(y[:count])


def measure(y):
    # BS.1770 / R128 gated integrated measurement of each exact section.
    p = sp.Popen(
        [
            "ffmpeg",
            "-v",
            "info",
            "-nostdin",
            "-hide_banner",
            "-nostats",
            "-f",
            "f32le",
            "-ac",
            "2",
            "-ar",
            str(F),
            "-i",
            "-",
            "-threads",
            "1",
            "-filter_threads",
            "1",
            "-af",
            "ebur128=framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        stdin=sp.PIPE,
        stderr=sp.PIPE,
        stdout=sp.DEVNULL,
    )
    raw = p.communicate(memoryview(y).cast("B"))[1].decode("utf8", "replace")
    assert p.returncode == 0
    return float(re.findall(r"[I]:\s+(-?[\d.]+) LUFS", raw)[-1])


def smooth01(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (10 + x * (-15 + 6 * x))


def ramps(y, lead, tail, softbegin):
    if lead:
        u = np.arange(lead, dtype="f") / lead
        # Delayed entry leaves space for a short release of the preceding recording.
        y[:lead] *= np.sin(smooth01((u - 0.10) / 0.9) * np.pi * 0.5)[:, None]
    else:
        l = round(F * (1.95 if softbegin else 0.29))
        y[:l] *= smooth01(np.arange(l, dtype="f") / l)[:, None]
    if tail:
        n = tail
        v = np.arange(n, dtype="f") / n
        # Only the outgoing track feeds this short decaying stereo room, not a new tune.
        src = y[-n:].copy()
        y[-n:] *= np.cos(smooth01(v / 0.87) * np.pi * 0.5)[:, None]
        for j in (0, 1):
            impulse = np.random.default_rng(j + 7021).standard_normal(
                int(2.3 * F), dtype=np.float32
            )
            impulse = signal.sosfilt(
                signal.butter(2, [175, 5300], "bandpass", fs=F, output="sos"), impulse
            )
            impulse *= np.exp(-np.arange(len(impulse)) / (F * 0.391))
            impulse *= 0.26 / np.linalg.norm(impulse)
            feed = (
                src[:, j] * smooth01((v - 0.06) / 0.31) * (1 - smooth01((v - 0.38) / 0.15))
            ).astype("f")
            y[-n:, j] += signal.oaconvolve(feed, impulse.astype("f"))[:n] * (
                1 - smooth01((v - 0.78) / 0.22)
            )
    else:
        n = round(1.63 * F)
        y[-n:] *= smooth01(np.arange(n, dtype="f")[::-1] / n)[:, None]


def music_for(dest, n):
    arrangement = plan(n)
    audit = []
    meta = []
    for j, (k, p, q, a, ov) in enumerate(arrangement):
        v = load_track(k, a * 800, (q - p) * 800)
        db = measure(v)
        pk = float(np.max(np.abs(v)))
        multiplier = min(0.805 / max(pk, 1e-4), 10 ** ((-19.45 - db) / 20))
        v *= multiplier
        nxt = arrangement[j + 1][-1] * 800 if j + 1 < len(arrangement) else 0
        ramps(v, ov * 800, nxt, a > round(60 * CROP[k][0]) + 2)
        dest[p * 800 : q * 800] += v
        audit.append(
            dict(
                source=k,
                cueStart=p,
                cueEnd=q,
                frames=q - p,
                sourceOffset=a,
                overlap=ov,
                lufs=db,
                level=round(multiplier, 6),
            )
        )
        meta.append([k, round(p / 60, 4), round(q / 60, 4), a / 60])
        del v
    Path("proof/music-%02d.json" % n).write_text(json.dumps(audit, indent=2), "utf8")
    return meta
