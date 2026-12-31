"""Find an actual resolving accent in the supplied audio and align its lead-in.
No generated notes or external recordings."""

import quiet
from welcome import *
from scipy import signal as sg


def analyse(a):
    x = a.mean(1)[::2]
    f, t, z = sg.stft(x, F // 2, nperseg=2880, noverlap=2880 - 120)
    amp = np.abs(z)
    bands = [(0, 160), (160, 3100), (3100, 8000)]
    chunk = np.array([np.sqrt(np.sum(amp[(f >= a) & (f < b)] ** 2, axis=0)) for a, b in bands])
    rise = np.sqrt(
        np.sum((np.diff(amp, axis=1).clip(min=0) * np.log(np.maximum(f[:, None], 1))) ** 2, axis=0)
    )
    return chunk, rise, t


if __name__ == "__main__":
    for st, d in [(25, 21), (129, 15)]:
        chunk, r, t = analyse(aud(music, st, d))
        p = sg.find_peaks(r, height=np.percentile(r, 79), distance=33)[0]
        print("times of transients", [(round(float(t[u]) + st, 3), int(r[u] * 1000)) for u in p])
        if st > 120:
            print("100ms dB in bass, mid & treble")
            for i in range(1940, len(r) - 20, 20):
                a = np.mean(chunk[:, i : i + 20], axis=1)
                print(
                    "%.2f" % ((i + 10) / 200 + st),
                    " ".join("%i" % x for x in 20 * np.log10(a + 0.000001)),
                )


def end(a, at):
    # A small stereo ambience fed only from the original sound around its last attack.
    r = round(at * F)
    d = round(2.05 * F)
    for ch in range(2):
        y = np.random.default_rng(821 + ch).normal(0, 1, d)
        y = sg.sosfilt(sg.butter(2, [140, 6200], "bandpass", fs=F, output="sos"), y)
        y *= np.exp(-np.arange(d) / (0.411 * F))
        y *= 0.39 / np.linalg.norm(y)
        n = a[r - round(0.8 * F) :, ch].copy()
        t = np.arange(len(n)) / F - 0.8
        n *= np.interp(t, [-0.8, -0.46, -0.13, 0.28, 0.7], [0, 0.18, 1, 1, 0])
        reverb = sg.oaconvolve(n, y, mode="full")[: len(n)]
        a[r - round(0.8 * F) :, ch] *= np.interp(
            t, [-0.8, 0.06, 0.24, 0.84, 1.36], [1, 1, 0.87, 0.13, 0]
        )
        a[r - round(0.8 * F) :, ch] += reverb
    return a


def demo(cut=32.825, offset=99.23077, dur=41.5):
    # st=1 matches the full film; lock the source drum fill to the same pulse.
    n = round(dur * F)
    a = startbed(dur)
    b = aud(music, cut + offset, dur - cut + 1)
    r = round((cut - 1) * F)
    b = b[: n - r] * 0.56
    t = np.arange(len(b)) / F
    q = curve(t, (0, 0), (0.088, 1))
    a[r:] = a[r:] * (1 - q) + b * q
    a = end(a, 139.52 - offset - 1)
    a[-round(0.29 * F) :] *= curve(np.arange(round(0.29 * F)) / F, (0, 1), (0.24, 0))
    return a
