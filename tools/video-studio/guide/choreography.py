"""Motion curves for the guide's typography and stationery.

Leave source movie clocks, pointer contact, audio and subtitle timings alone.
Endpoints have zero speed. No elastic bounce and no superimposed text frames.
"""

from __future__ import annotations


def unit(x):
    return 0.0 if x <= 0 else 1.0 if x >= 1 else x


def settle(u):
    """Integral of 105*x^2*(1-x)^4 on [0, u]. Stops precisely at the baseline."""
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return unit(u**3 * (35 + u * (-105 + u * (126 + u * (-70 + 15 * u)))))


def glide(u):
    """Symmetric minimum-jerk curve for a move with two readable endpoints."""
    u = unit(u)
    return unit(u**3 * (10 + u * (6 * u - 15)))


def arrive(t, at=0.0, duration=0.38):
    return settle((t - at) / max(0.001, duration))


def leave(left, duration=0.22):
    """Visibility of an outgoing element. Slow takeoff, faster through its exit."""
    return settle(left / max(0.001, duration))


def action(t, start, end):
    """Blend a small anticipation with a longer settle. Works for reversed gates."""
    if start == end:
        return float(t >= start)
    u = (t - start) / (end - start)
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return 0.77 * settle(u) + 0.23 * glide(u)


def local(t, boundaries):
    """Time since the active caption began, including random-access previews."""
    frame = round(60 * t)
    a = 0
    for key in boundaries:
        if key > frame:
            break
        a = key
    return (frame - a) / 60


def group(c, progress, x=0, y=0, anchor=None, scale=0.0):
    """Start a local transform. Caller balances it with c.restore()."""
    if progress < 1:
        c.saveLayerAlpha(None, round(255 * unit(progress)))
    else:
        c.save()
    off = 1 - unit(progress)
    if off <= 0:
        return
    c.translate(x * off, y * off)
    if anchor is not None and scale:
        ax, ay = anchor
        c.translate(ax, ay)
        c.scale(1 - scale * off, 1 - scale * off)
        c.translate(-ax, -ay)


def strip(c, image, top, travel, opacity, dx=0):
    """Moving paper is rasterized once. At rest it lands at exact integer pixels."""
    from pen import pic

    if opacity <= 0.001:
        return
    pic(c, image, dx, top + travel, image.width(), image.height(), unit(opacity))


def words(c, draw, t, text, x, y, *args, wait=0, length=0.36, lift=12, dx=0, **kwargs):
    """A small independent entrance for a line printed on a larger moving card."""
    p = arrive(t, wait, length)
    if p <= 0:
        return
    prior = kwargs.pop("op", 1.0)
    return draw(c, text, x + dx * (1 - p), y + lift * (1 - p), *args, op=prior * p, **kwargs)
