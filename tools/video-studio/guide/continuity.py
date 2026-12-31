"""One monotone clock per native operation. Timings in source seconds, geometry in desktop pixels.
The delivery uses the same source clock for the hand, the focus mark and the movie."""

from dataclasses import replace
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right

GO = set()
NOTES = {}
MOVES = {}


def change(k):
    return P[k[:2]][k[2]][k[3]]


def setv(k, **params):
    a = P[k[:2]][k[2]]
    a[k[3]] = replace(a[k[3]], **params)


def lane(k, m):
    GO.add(k[:2])
    MOVES[k] = m


def note(k, *text):
    GO.add(k[:2])
    NOTES[k] = text


def rerange(ch, idx, groups):
    for j, pairs in enumerate(groups):
        assert len(pairs) == len(P[ch, idx][j])
        for z, (a, b) in enumerate(pairs):
            setv((ch, idx, j, z), begin=a, end=b)


def init(pages):
    global P
    P = pages
    from takes import M, P as Still

    # Preserve the pointer trajectory through navigation and file operations.
    rerange(2, 2, [[(6.25, 6.52)], [(6.52, 11.17)]])
    rerange(3, 1, [[(2.32, 12.28)], [(12.28, 18.85), (0.81, 3.27)]])
    setv((3, 1, 1, 1), start=0.64)
    rerange(3, 2, [[(3.27, 9.57)], [(9.57, 11.59)]])
    rerange(3, 3, [[(0.58, 2.55)], [(2.55, 5.13)]])
    rerange(3, 4, [[(5.13, 10.58)], [(2.12, 4.87), (4.87, 11.85)]])
    setv((3, 4, 1, 1), start=0.35)
    # Downloads flyout goes away during the take. The optional fallback is an explicitly labelled close-up.
    setv((3, 5, 0, 0), what="回看备用入口")
    rerange(3, 6, [[(1.19, 6.06)], [(6.06, 10.59), (10.59, 14.5)]])
    rerange(3, 7, [[(2.99, 7.65)], [(7.65, 10.41)]])
    rerange(3, 8, [[(10.41, 12.2)], [(12.2, 16.54), (16.54, 19.73)]])
    rerange(3, 9, [[(19.73, 22.98)], [(22.98, 23.6)]])
    rerange(3, 10, [[(23.6, 24.33)], [(24.33, 24.9)]])
    rerange(3, 11, [[(7.95, 11.84)], [(11.84, 14.51)]])
    rerange(3, 15, [[(1.34, 6.86)], [(6.86, 10.96)]])
    rerange(3, 16, [[(10.96, 18.75)], [(18.75, 21.41)]])
    rerange(3, 17, [[(2.41, 5.31)], [(5.31, 9.55), (9.55, 12.37)]])
    rerange(3, 18, [[(12.37, 12.60)], [(12.60, 16.96)]])
    rerange(3, 19, [[(16.96, 23.04)], [(23.04, 23.68)]])
    rerange(3, 21, [[(1.36, 4.26)], [(4.26, 7.76)]])
    rerange(3, 22, [[(7.76, 10.45)], [(10.45, 12.15)]])
    rerange(4, 1, [[(12.15, 13.76)], [(13.76, 17.54)]])
    rerange(4, 2, [[(17.54, 21.57)], [(21.57, 25.31)]])
    rerange(4, 3, [[(25.31, 31.67), (6.67, 9.03)], [(9.03, 13.58)]])
    rerange(4, 4, [[(13.58, 18.97)], [(1.18, 7.57)]])
    rerange(4, 5, [[(7.57, 14.47)], [(4.43, 7.08), (7.08, 11.72)], [(11.72, 18.14)]])
    # The actual instance, once chosen, must not jump back to the list.
    P[4, 12][1][0] = M(
        "player",
        5.28,
        5.65,
        "回到「启动」页",
        (548, 660, 249, 58),
        (509, 259, 896, 546),
        "核对版本",
    )
    rerange(4, 13, [[(5.65, 7.7)], [(7.7, 11.51)]])
    rerange(4, 14, [[(11.51, 15.89)], [(15.89, 18.25)]])
    rerange(4, 15, [[(18.25, 19.43)], [(19.43, 21.81)]])
    rerange(4, 17, [[(21.81, 25.42), (25.42, 29.4)], [(29.4, 31.4)]])
    from installation import courses

    courses(P, lane, note)
    from machine import features

    features(P, lane, note)
    from recovery import scenes

    scenes(P, lane, note)
    normalise()


def normalise():
    from cut import parse

    _, g, _ = parse()
    for key, rows in P.items():
        i = g[key[0]][key[1]]
        assert len(i.durs) == len(rows), (key, i.durs)
        for j, seq in enumerate(rows):
            for p, v in enumerate(seq):
                if not v.name.endswith(".mp4"):
                    continue
                assert v.end >= v.begin and v.start >= 0 and (p or not v.start)
                span = i.durs[j] / 60 * ((seq[p + 1].start if p + 1 < len(seq) else 1) - v.start)
                assert span > 0.19, (key, j, p)
                rate = max(v.speed, (v.end - v.begin) / (span - 0.13))
                if rate > v.speed:
                    setv((*key, j, p), speed=rate)


def clock(i, fr):
    from cinema import where

    j, tt, tall = where(i, fr)
    arr = P[(i.ch, i.index)][j]
    z = max(0, bisect_right([v.start * tall for v in arr], tt) - 1)
    v = arr[z]
    stop = arr[z + 1].start if z + 1 < len(arr) else 1
    return (i.ch, i.index, j, z), v, tt - v.start * tall, (stop - v.start) * tall


def prevkey(i, previous, k):
    ch, idx, j, z = k
    if z > 0:
        return ch, idx, j, z - 1
    if j > 0:
        return ch, idx, j - 1, len(P[ch, idx][j - 1]) - 1
    if previous and (previous.ch, previous.index) in GO and previous.globalidx == i.globalidx - 1:
        a = (previous.ch, previous.index)
        j = len(P[a]) - 1
        return (*a, j, len(P[a][j]) - 1)


def timepos(v, a):
    return 0.05 + (a - v.begin) / v.speed


def draw(pl, c, fr):
    from cinema import (
        mat,
        movie,
        camera,
        aspect,
        blendpose,
        picture,
        herm,
        inside,
        place,
        atom,
        gate,
    )
    from sequences import LEFT, layout_note, A
    from controls import keys, mouse, badge
    from pen import box, white, tx, centered

    i = pl.i
    total = fr / 60
    k, v, t, L = clock(i, fr)
    prev = prevkey(i, pl.prev, k)
    last = change(prev) if prev else None
    img = movie(pl, v, t)
    w, h = img.width(), img.height()
    mat.bed(c, i.ch, total)
    slot = LEFT
    end = camera(w, h, v.rect, v.lens, slot)
    same = last and last.name == v.name and abs(last.end - v.begin) < 0.15
    if same:
        beg = camera(w, h, last.rect, last.lens, slot)
    else:
        beg = aspect(w, h, slot)
    move = MOVES.get(k)
    shift = min(1.17, max(0.41, L * 0.29))
    delay = 0.035 if same else 0.35
    if move:
        shift = min(shift, max(0.36, timepos(v, move[1]) - 0.23))
    pose = blendpose(beg, end, herm((t - delay) / shift))
    picture(c, img, pose, w, h, slot)
    if v.rect:
        r = place(pose, v.rect)
        start = max(0.12, timepos(v, v.appear))
        op = gate(t, start, start + 0.22) * (1 - gate(t, L - 0.32, L - 0.08))
        if v.hide < 999:
            op *= 1 - gate(v.time(t), v.hide - 0.11, v.hide)
        if op > 0.005 and inside(r, slot):
            atom(c, *r, t - start, op, 0xFF009C93)
    if move:
        cmd, hit, verb, hint = move
        cmd = cmd.split()
        mousekey = cmd[-1] if cmd[-1] in ("double", "left", "right", "wheel") else ""
        if mousekey:
            cmd.pop()
        key = timepos(v, hit)
        if cmd:
            lastkey = len(cmd) - 1 + bool(mousekey)
            events = [
                (x, max(0.04, key - 0.36 * (lastkey - ix)), key + 0.24 + 0.22 * (lastkey - ix))
                for ix, x in enumerate(cmd)
            ]
            if mousekey:
                keys(c, 1545, 264, 623, events, t, cmd)
                mouse(c, 1545, 547, 133, mousekey, t, (key,), 0, -4)
            else:
                keys(c, 1545, 410, 634, events, t, cmd)
        elif mousekey:
            times = (key - 0.17, key) if mousekey == "double" else (key,)
            mouse(c, 1545, 404, 249, mousekey, t, times, 0, -4)
        label = " + ".join(
            cmd
            + (
                [{"right": "右键", "left": "左键", "double": "左键", "wheel": "滚轮"}[mousekey]]
                if mousekey
                else []
            )
        )
        badge(c, 1545, 678, 619, label, verb, hint, t)
    else:
        words = NOTES[k]
        head, focus, *lines = words
        if k[:2] == (5, 5):
            from pen import pic

            import choreography as motion

            accent = mat.orange
            motion.group(c, motion.arrive(t, 0, 0.47), x=16, y=20)
            mat.card(c, 1239, 173, 616, 644, 32)
            motion.words(
                c,
                tx,
                t,
                "另一次启动的报错实拍",
                1275,
                256,
                39,
                accent,
                "Medium",
                "l",
                540,
                wait=0.065,
            )
            pic(c, "stills/shot-05-05.png", 1253, 299, 588, 130, motion.arrive(t, 0.12, 0.31))
            tx(c, focus, 1277, 543, 57, mat.deep, "Bold", "l", 545, gate(t, 0.04, 0.52))
            for z, s in enumerate(lines):
                tx(
                    c,
                    s,
                    1279,
                    616 + z * 69,
                    37,
                    mat.slate,
                    "Medium",
                    "l",
                    532,
                    motion.arrive(t, 0.33 + 0.20 * z, 0.5),
                )
            c.restore()
        else:
            layout_note(
                c,
                i,
                t,
                A(
                    v,
                    head,
                    focus,
                    *lines,
                    tag="请留意"
                    if head in ("断网实录", "先停一下", "没有下载功能")
                    else "跟着操作",
                ),
                L,
            )
    lab = (
        "× %.1f" % v.speed if v.speed > 1.39 and v.time(t) < v.end - 0.01 else v.what or "操作实录"
    )
    if v.name.endswith(".mp4") and t > timepos(v, v.end) + 0.47 and L - t > 0.08:
        lab = "暂停核对"
    mat.head(c, i, i.heading, v.title, i.role, lab, total, 0, fr / i.frames)
