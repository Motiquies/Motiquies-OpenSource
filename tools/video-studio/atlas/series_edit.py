"""Render a separate cut for each audience without desktop interaction or lossy intermediates."""

import quiet
from routes import *
from titles import show, endlinks
from render import writer, probe, flow, expose, sk, cv2, native, surface
from director import Play
from shore import Rush
import os, sys, time
import folio as mat


def stream(f, seq, enter, leave, prefix):
    b, s, c = surface()
    n = f.no
    vis = f.key
    outname = prefix + vis
    dest = PART / (outname + ".mp4")
    tmp = PART / (outname + "-wip.mp4")
    journal = PART / (outname + ".log")
    logfile = journal.open("w", encoding="utf8", buffering=1)
    mat.SHOW_NO = vis
    mat.header_image.cache_clear()
    frames = 0
    tail = None
    before = None
    expected = (
        sum(G[ch][idx].frames for ch, idx in seq) + int(enter) * f.intro + int(leave) * f.ends
    )
    tm = time.monotonic()

    def progress(name):
        print(name, frames, "/", expected, f"{time.monotonic() - tm:.1f}s", file=logfile)

    def push():
        nonlocal frames
        o.stdin.write(b.data)
        frames += 1

    def cp():
        return native(b, True)

    progress("begin")
    o = writer(tmp, 3)
    try:
        if enter:
            v = Rush("footage/" + f.scene + ".mp4")
            if not n:
                prev = Rush("parts/C00.mp4")
                try:
                    im = prev(prev.n - 1)
                finally:
                    prev.close()
            try:
                for j in range(f.intro):
                    show(c, f, j, v)
                    if not n and j < 40:
                        expose(c, b, "sketch", None, im, j, 40, n)
                    push()
                tail = b.copy()
                progress("clock")
            finally:
                v.close()
        for cnt, (ch, idx) in enumerate(seq):
            i = scaled(G[ch][idx], n)
            p = Play(i, ITEMS, G)
            # Avoid sliding in from the previous slide of a *different* route.
            if not before or before.globalidx != i.globalidx - 1:
                p.prev = before or p.prev
                p.bp = None
                effect, N = "leaf", 24
            else:
                effect, N = flow(i, before, False)
            if before and getattr(i, "fn", "") == "extension":
                from labfilm import notes

                current = notes.get((ch, idx))
                last = notes.get((before.ch, before.index))
                if current and last:
                    p.prev = before
                    if current[0][0].name == last[-1][0].name:
                        N = 0
                    elif all(
                        ".mp4" in a[0].name and "take-reel/" in a[0].name
                        for a in (current[0], last[-1])
                    ):
                        N = 0
            if tail is None:
                N = 0
            if getattr(i,'retake','') and before and getattr(before,'retake','')==i.retake:
                N = 0
            still = cp() if N and effect in ("leaf", "sketch") else None
            try:
                for j in range(i.frames):
                    p.draw(b, c, j)
                    if j < N and tail is not None:
                        expose(c, b, effect, tail, still, j, N, i.globalidx)
                    push()
            finally:
                p.close()
            tail = b.copy()
            before = i
            progress("%02d.%02d" % (ch, idx))
        if leave:
            v = Rush("footage/" + f.scene + ".mp4")
            still = cp() if tail is not None else None
            try:
                for j in range(f.ends):
                    endlinks(c, f, j, v)
                    if j < 35 and still:
                        expose(c, b, "sketch", tail, still, j, 35, n)
                    push()
                progress("end")
            finally:
                v.close()
    finally:
        o.stdin.close()
        rc = o.wait()
        mat.SHOW_NO = None
        mat.header_image.cache_clear()
    assert rc == 0 and int(probe(tmp)) == frames == expected
    os.replace(tmp, dest)
    progress("OK")
    logfile.close()
    print("OK", dest, frames, flush=True)
    return dest


def renderfilm(n):
    if n == 0:
        from overture import render0

        return render0()
    f = T[n]
    return stream(f, f.path, True, True, "S")


if __name__ == "__main__":
    for t in sys.argv[1:]:
        renderfilm(int(t))
