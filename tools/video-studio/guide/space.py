"""One continuous desk, in projective coordinates shared with the line drawing in shore.py.
All computer imagery originates in a full Windows capture or the in-world camera.
The phone turns on its stand. Its glass keeps a fixed ratio throughout."""

from pen import *
from shore import pcglass, deskbg, phone_shadow, DESK, PALM, phone_ink, studio_sky, mapped, Rush
from studiofilm import hand, leg, of, mark
import folio as mat


def interpolate(q, a, b):
    return [(mix(i[0], j[0], q), mix(i[1], j[1], q)) for i, j in zip(a, b)]


def rect(x=0, y=0, w=1920, h=1080):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def deskview(x, y, w, tip=0.009):
    h = w * 9 / 16
    return [
        (x, y),
        (x + w, y + tip * w * 0.43),
        (x + w * (1 - tip * 0.71), y + h - tip * w * 0.42),
        (x + tip * w, y + h + tip * w * 0.42),
    ]


@lru_cache(1)
def setpiece():
    b, s, c = surface(4050, 1830)
    c.translate(1170, 423)
    studio_sky(c)
    pic(c, deskbg(), -150, -90, 2220, 1260)
    return s.makeImageSnapshot()


def cellpose(r, uplift=0):
    # Rotate the portrait phone to landscape around its physical centre.
    cx = sum(x for x, y in PALM) / 4
    cy = sum(y for x, y in PALM) / 4
    ang = r * pi * 0.5
    sa, ca = sin(ang), cos(ang)
    return [
        (cx + (x - cx) * ca + (y - cy) * sa, cy - 84 * uplift - (x - cx) * sa + (y - cy) * ca)
        for x, y in PALM
    ]


def quadmap(src, dst):
    m = sk.Matrix()
    assert m.setPolyToPoly(src, dst)
    return m


def glass(c, phone, r, uplift, face):
    if uplift < 0.83:
        phone_shadow(c, 1 - gate(uplift, 0.43, 0.81))
    cell = cellpose(r, uplift)
    mapped(c, cell, 500, 1080)
    phone_ink(c, 1)
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(0, 0, 500, 1080), 50, 50), True)
    c.drawRect(R(0, 0, 500, 1080), paint(0xFF10293B))
    if r > 0.0001:
        c.save()
        c.translate(250, 540)
        c.rotate(90 * r)
        if phone:
            of(c, phone, -250 - 290 * r, -540 + 290 * r, 500 + 580 * r, 1080 - 580 * r)
        if face:
            a = gate(r, 0.78, 0.991)
            if a:
                box(c, -541, -253, 1082, 506, 0, alpha(0xFF112A40, a))
                pic(c, face, -444.44, -250, 888.88, 500, a)
        c.restore()
    elif phone:
        of(c, phone, 0, 0, 500, 1080)
    c.restore()
    box(c, 173, -25, 154, 9, 4, navy)
    dot(c, 364, -20, 6, mid, navy, 3)
    box(c, 163, 1090, 174, 9, 4, 0xFF457EB4)
    c.restore()


def screenrect(cell):
    # Ends of actual 16:9 content in the wider landscape display.
    m = quadmap(rect(0, 0, 500, 1080), cell)
    return [tuple(m.mapXY(x, y)) for x, y in ((500, 95.56), (500, 984.44), (0, 984.44), (0, 95.56))]


@lru_cache(3)
def backdrop_key(vals):
    b, s, g = surface()
    g.clear(0xFFF6FAFD)
    g.concat(sk.Matrix.MakeAll(*vals))
    pic(g, setpiece(), -1170, -423, 4050, 1830)
    return s.makeImageSnapshot()


def world(c, feed, phone, cam=None, turn=0, lift=0, face=None, warp=None, draw=None, fixed=False):
    m = warp if warp is not None else quadmap(DESK, cam or DESK)
    c.save()
    if fixed:
        c.drawImage(backdrop_key(tuple(m.get9())), 0, 0)
        c.concat(m)
    else:
        c.clear(0xFFF6FAFD)
        c.concat(m)
        pic(c, setpiece(), -1170, -423, 4050, 1830)

    def visible(z):
        if feed:
            pic(z, feed, 0, 0, W, H)
        if draw:
            draw(z)

    pcglass(c, visible)
    glass(c, phone, turn, lift, face)
    c.restore()


def connector(c, src, dst, t, th=teal, delay=0.06):
    x, y = src
    u, v = dst
    q = gate(t, delay, delay + 0.83)
    curve(c, [(x, y), (x + (u - x) * 0.47, y, x + (u - x) * 0.52, v, u, v)], alpha(white, q), 13, q)
    curve(c, [(x, y), (x + (u - x) * 0.47, y, x + (u - x) * 0.52, v, u, v)], th, 5, q)
    if q:
        dot(c, x, y, 7 * q, white, th, 4)
    if q > 0.9:
        dot(c, u, v, 8 * gate(q, 0.9, 1), white, th, 4)
