"""Text choreography: a fixed reading baseline; tethered annotations take the object's angle."""

from shore import *
import re
from functools import lru_cache
from cut import F
from care import marked
from choreography import arrive, leave, strip


@lru_cache(2048)
def wrap(text, target=1640, sz=47, weight="Medium"):
    if measure(text, sz, weight) <= target:
        return [text]
    best = (10**9, None)
    for j in range(3, len(text) - 2):
        a, b = text[:j].strip(), text[j:].strip()
        if (
            not a
            or not b
            or a[-1] in "《「（【、〈『“( /".replace(" ", "")
            or b[0] in "。，？「」！？》）、；：」』…%”"
        ):
            continue
        # Prefer intact English words, examples, menu labels and measurements.
        if re.search(r"[A-Za-z0-9_/+.-]$", text[:j]) and re.match(r"^[A-Za-z0-9_/+.-]", text[j:]):
            continue
        sizes = [measure(w, sz, weight) for w in [a, b]]
        score = (
            abs(sizes[0] - sizes[1]) * 0.26
            + max(0, max(sizes) - target) * 2.6
            - (
                290
                if a[-1] in "。！？"
                else 155
                if a[-1] in "，；："
                else 12
                if a[-1] == " "
                else 0
            )
        )
        score += 320 * (a.count("「") != a.count("」")) + 150 * (a.count("（") != a.count("）"))
        score += 90 * (text[j] in "的和是下上下次个里吗了吧表")
        if score < best[0]:
            best = score, [a, b]
    return best[1] or [text]


@lru_cache(52)
def band(text, dark=False, layer=-1):
    from folio import caption_card

    b, s, c = surface(1920, 225)
    c.clear(0)
    from care import marked, notice_card

    warning = marked(text)
    if warning:
        notice_card(c, warning, layer)
    else:
        caption_card(c, wrap(text), dark, layer)
    return s.makeImageSnapshot()


def cue_card(c, text, age, left, dark=False):
    """Move the paper, marker and each line, then hold still while reading.

    The first frame of a safety message is readable, even if paused. We
    reuse the settled image outside a short entrance and departure.
    """
    if not text or age < 0 or left <= 0:
        return
    alert = marked(text) is not None
    if age >= 0.32 and left >= 0.16:
        strip(c, band(text, dark), 855, 0, 1)
        return
    # One caption only at every time. Never blend words from adjacent cues.
    layers = 4 if alert or len(wrap(text)) == 2 else 3
    for j in range(layers):
        wait = (0, 0.018, 0.035, 0.058)[j]
        show = arrive(age, wait, 0.215 if j else 0.24)
        exit_op = leave(left, 0.12 if not alert else 0.10)
        if alert:
            opacity = (0.95 + 0.05 * show) * exit_op
            dy = (5, 7, 8, 9)[j] * (1 - show)
        else:
            opacity = arrive(age, wait, 0.122) * exit_op
            dy = (19, 22, 25, 27)[j] * (1 - show)
        dx = (0, -7 if not alert else -3, 0, 0)[j] * (1 - show)
        strip(c, band(text, dark, j), 855, dy + 9 * (1 - exit_op), opacity, dx)


def subtitle(c, it, fr, dark=False):
    if not it.sub or it.kind == "opener":
        return
    j = 0
    while j < len(it.sub) - 1 and fr >= it.local[j + 1]:
        j += 1
    if it.kind == "end" and j:
        return
    lead = 12 if j == 0 else 1
    if fr - it.local[j] < lead:
        return
    cue_card(c, it.sub[j], (fr - it.local[j] - lead + 1) / 60, (it.local[j + 1] - fr) / 60, dark)


def hand(c, s, x, y, sz, u, maxw=1080, color=ink, align="l", opacity=1, weight="Medium"):
    if u <= 0 or not s or opacity <= 0:
        return
    text_in(c, s, x, y, sz, u, color, weight, align, maxw, opacity, 0.32 / max(1, len(s) - 1))


def label(
    c,
    pt,
    at,
    name,
    qual,
    t,
    limit=640,
    sz=59,
    angle=0,
    dark=False,
    opacity=1,
    tint=None,
    soft=True,
    turn=None,
):
    if t <= 0 or opacity <= 0:
        return
    x, y = at
    px, py = pt
    right = px > x
    col = white if dark else ink
    accent = tint or (0xFFFFD68E if dark else teal)
    # A leader is anchored to the point of contact. It does not move the subtitle.
    grow = out(t / 0.78)
    words = (t - 0.22) / 0.74
    second = (t - 0.52) / 0.72
    if soft:
        haze(
            c,
            x,
            y + 12,
            limit * 0.89 + 68,
            186,
            0xFF001733 if dark else white,
            0.88 * opacity * grow,
        )
        haze(
            c,
            x,
            y + 14,
            limit * 0.75 + 47,
            121,
            0xFF021B37 if dark else white,
            0.85 * opacity * grow,
        )
    w = min(limit, max(measure(name, sz, "Medium"), measure(qual, sz * 0.65, "Medium")))
    sign = 1 if right else -1
    anchor = x + sign * (w * 0.5 + 12)
    bend = px + 0.64 * (anchor - px)
    if abs(px - anchor) < 96 or abs(px - x) < w * 0.48:
        end = x
        y0 = y + (73 if py > y else -71)
        pts = [(px, py), (px, mix(py, y0, 0.57), x, mix(py, y0, 0.48), x, y0)]
    else:
        end = anchor
        y0 = y + 2
        pts = [(px, py), (mix(px, end, 0.44), py, mix(px, end, 0.50), y0, end, y0)]
    # A light key separates the travelling stroke from the scene.
    stroke(c, path(pts), alpha((0xFF061C36 if dark else white), opacity * 0.72), 7.3, grow)
    stroke(c, path(pts), alpha(accent, opacity), 3.55, grow)
    if grow > 0.08:
        dot(
            c,
            px,
            py,
            6.6,
            alpha(accent, opacity),
            alpha(white, 0.82 * opacity),
            1.4,
            gate(grow, 0.08, 0.43),
        )
    if turn and turn[1] > 0:
        headline, clock, length = turn
        # One travelling stroke explains that the next sentence still refers to this item.
        fill = gate(clock, 0, min(2.07, length * 0.28))
        tail = gate(clock, 0.49, min(2.72, length * 0.39))
        if fill > tail:
            stroke(
                c, path(pts), alpha(0xFFF6AF4E if dark else 0xFF1395AE, opacity), 5.5, fill, tail
            )
    dot(c, px, py, 10 * grow, alpha(white, opacity), alpha(accent, opacity), 3.28)
    dot(c, px, py, 4 * grow, alpha(accent, opacity))
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    hand(c, name, 0, 1, sz, words, limit, col, "c", opacity, "Bold")
    if turn and turn[1] > 0:
        headline, clock, length = turn
        begin = min(1.66, length * 0.24)
        show = gate(clock, begin - 0.3, begin + 0.24)
        if show < 1:
            hand(c, qual, 0, sz * 0.92, sz * 0.67, second, limit, accent, "c", (1 - show) * opacity)
        if show:
            hand(
                c,
                headline,
                0,
                sz * 0.92,
                sz * 0.67,
                (clock - begin + 0.11) / 1.18,
                limit,
                accent,
                "c",
                show * opacity,
            )
            w2 = min(limit, measure(headline, sz * 0.67, "Medium"))
            a = gate(clock, begin + 0.97, length * 0.77)
            b = gate(clock, length * 0.71, length - 0.8)
            if a > b:
                curve(
                    c,
                    [
                        (-w2 * 0.5, sz * 1.21),
                        (-w2 * 0.17, sz * 1.16, w2 * 0.18, sz * 1.22, w2 * 0.5, sz * 1.17),
                    ],
                    alpha(accent, 0.72 * opacity),
                    2.8,
                    a,
                    b,
                )
    else:
        hand(c, qual, 0, sz * 0.92, sz * 0.67, second, limit, accent, "c", opacity)
    c.restore()


def elapsed(it, fr):
    return fr / 60, (it.start + fr) / 60, fr / it.frames, it.frames / 60


# LENS FIN
