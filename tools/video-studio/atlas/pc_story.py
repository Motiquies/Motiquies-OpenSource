"""Companion shots made from the owner's archived V44 film and gameplay.

The desktop, camera, subs, cursor and timing come from the existing guide.
Only the right-hand explanation is replaced. The archive must be mounted
locally through reel_room. No game assets or unlicensed music ship here.
"""
from functools import lru_cache
from math import pi, sin

import cv2
import numpy as np

from pen import (
    R, alpha, box, curve, dot, grad, line, measure, mix, pic, rgb,
    save, shade, sk, tx, white,
)
from choreography import arrive, glide
from review_motion import DEEP, JADE, OCEAN, TEXT, WARM, PLUM, blend, mat
from controls import mouse
from director import subtitle
from reel_room import reel
from shore import native

_SHOTS = {'02': (4, 3), '02B': (4, 14), '03': (5, 1), '04': (5, 1)}

# Each box is inside a single picture from the team's own V44 cards, in
# native pixels. None of their captions or historic version numbers appear.
# reel_room verifies each file against the owner's archive before decoding.
_ITEMS = {
    'chest': ('246', (44, 55, 191, 202)),
    'store': ('248', (44, 55, 191, 202)),
    'book': ('235', (44, 55, 191, 202)),
    'compass': ('236', (44, 55, 191, 202)),
    'name': ('237', (40, 60, 187, 207)),
    'glider': ('321', (50, 67, 205, 220)),
    'boat': ('312', (61, 82, 368, 305)),
}


@lru_cache(maxsize=18)
def _item(key, frame=119):
    label, (x, y, g, j) = _ITEMS[key]
    image = reel(label).get(frame)[y:j, x:g]
    # Keep white paper, metal and highlights in the original flat-background
    # recordings. Only pixels touching the outer matte can be transparent.
    color = image.astype(np.float32)
    corner = np.median(color[:5, :5], axis=(0, 1))
    delta = np.max(np.abs(color-corner), axis=2)
    matte = (delta < 27).astype(np.uint8)
    cv2.floodFill(matte, None, (0, 0), 2)
    coverage = np.where(matte == 2, np.clip((delta-9)/18., 0., 1.), 1.)
    premul = np.clip(color-corner*(1.-coverage[..., None]),
                     0., 255.*coverage[..., None])
    pixels = np.dstack([premul, coverage*255]).astype(np.uint8)
    return native(pixels)


def _show(c, item, x, y, width, q=1., frame=119):
    if q <= .001 or width <= 1:
        return
    still = _item(item, frame)
    height = width*still.height()/still.width()
    pic(c, still, x-width/2, y-height/2, width, height, q)


@lru_cache(maxsize=6)
def _coast(frame):
    raw = reel('0-sea-mid').get(frame)
    image = cv2.resize(raw, (800, 450), interpolation=cv2.INTER_AREA)
    return native(cv2.cvtColor(image, cv2.COLOR_BGR2BGRA))


def _backdrop(c, tone, h):
    c.drawRect(R(0, 0, 610, h),
               grad(0, 0, 0, h, white, rgb(tone, white, .906), white,
                    stops=[.04, .48, .95]))


def _envelope(t, start, stop, delay=.28):
    return arrive(t, start, delay)*(1-blend(t, stop-delay, delay))


def _words(c, s, x, y, size, hue=DEEP, width=540, q=1, align='c', weight='Bold'):
    if q > .002:
        tx(c, s, x, y+(1-q)*11, size, hue, weight, align, width, q)


def _phase(c, t, rows, y, size, color, x=305, width=553, align='c', weight='Bold'):
    # One line at a time. Never crossfade two sets of glyphs in one place.
    for begin, end, text in rows:
        if begin <= t < end:
            _words(c, text, x, y, size, color, width, _envelope(t, begin, end), align, weight)
            return


def _hand(c,t,active,contacts):
    """Reuse the series mouse. No virtual pointer or moving wheel."""
    if active<.003:
        return
    save(c,531,92+(1-active)*18,.89+.11*active,0,active)
    mouse(c,0,0,91,'double' if len(contacts)>1 else 'left',t,contacts,0,-4,label=False)
    c.restore()


def _portable(c, t, h):
    _words(c, '便携版  /  解压示意', 37, 63, 32, JADE, 442, arrive(t, 0, .49), 'l')
    _phase(c, t, [(0, 4.45, '取出文件，原包还在'),
                  (4.45, 6.58, '名字像，类型不同'),
                  (6.58, 9.73, '双击普通文件夹'),
                  (9.73, 13.62, '里面还有一个 ZIP')],
           124, 43, DEEP, 39, 416, 'l')

    # An intact chest stays behind. Copies of the cargo enter storage.
    part = glide((t-.42)/1.09)
    reveal = glide((t-9.42)/1.03)
    cx = mix(305, 135, part)-247*reveal
    cy = 321
    dx = mix(492, 466, part)-161*reveal
    original = 1-reveal
    pinch = sum(sin(pi*glide((t-a)/.154)) for a in (9.27, 9.445))
    size = 176+46*(1-part)
    shade(c, cx, cy+size*.54, 119, 26, .22*original)
    _show(c, 'chest', cx, cy, size, original)
    _words(c, '原 ZIP', cx, 503, 38, OCEAN, 221, arrive(t, .12, .4)*original)
    if part > .01:
        size = part*(176-10*pinch+37*reveal)
        shade(c, dx, cy+size*.54, 129, 29, .19*part)
        _show(c, 'store', dx, cy, size, part)
        _words(c, '文件夹', dx, 503, 38, JADE, 228, part*original)
    # First visible after the copy is under way. The direction of travel
    # stays constant. The pulse afterwards corresponds to the real double click.
    a = _envelope(t, 1.2, 5.69, .38)
    if a > .001:
        line(c, (235, cy), (366, cy), alpha(JADE, a*.53), 4)
        curve(c, [(350, cy-13), (366, cy), (350, cy+13)], alpha(JADE, a), 5)
    for at, item in ((1.09, 'book'), (1.75, 'compass'), (2.49, 'book')):
        u = glide((t-at)/1.98)
        if 0 < u < 1:
            q = min(1., u*8., (1.-u)*8.)
            _show(c, item, mix(cx+39, dx-41, u), cy-125*sin(pi*u),
                  81*q, q)
    focus = _envelope(t, 5.79, 9.79, .42)
    if focus > .001:
        line(c, (dx-80, 524), (dx+80, 524), alpha(JADE, focus), 5, focus)
    _phase(c, t, [(.23, 4., '解压时会多出一个文件夹'),
                  (4., 6.54, '看文件名右边的「类型」'),
                  (6.54, 9.78, '左键在原地连按两下')],
           605, 36, TEXT, weight='Medium')
    _hand(c, t, _envelope(t, 6.38, 10.07, .32), (9.29333, 9.46333))
    # Exact file names from rfolders.mp4. modpack.zip is not a second
    # extraction step. Keep the command file's exact spelling for reference.
    for j, (name, action, color) in enumerate((
            ('modpack.zip', '保留完整', OCEAN),
            ('Start-Motiquies.cmd', '接下来打开', JADE))):
        q = arrive(t, 9.88+.54*j, .49)
        y = 538+j*68
        _words(c, name, 38, y, 35, DEEP, 336, q, 'l')
        _words(c, action, 573, y, 33, color, 187, q, 'r')


def _connection(c, t, h):
    _words(c, '离线账号  /  联机示意', 36, 63, 32, JADE, 428, arrive(t, 0, .46), 'l')
    _phase(c, t, [(0, 2.6, '自己填游戏名'),
                  (2.6, 4.69, '断网就连不上'),
                  (4.69, 7.05, '要进服，得联网'),
                  (7.05, 10.62, '切到英文输入法'),
                  (10.62, 13.94, '填网名，不填实名')],
           124, 43, DEEP, 39, 412, 'l')

    # The name tag is the actual material from V44. The coast is shown as
    # a still until the example link is complete. Then the same frame starts
    # playing forward and widens, keeping the action inside the game.
    initial = glide((t-.35)/1.31)
    connected = glide((t-4.38)/1.29)
    enter = glide((t-5.97)/1.47)
    y = 319
    name_x = 305-196*initial-77*enter
    scene_x = mix(468, 305, enter)+250*(1-initial)
    scene_w = 197+345*enter
    scene_h = 194+108*enter
    name_w = 203-53*initial
    tag = 1.-glide(enter*1.7)
    if tag > .001:
        shade(c, name_x, y+name_w*.53, 98, 23, .16*tag)
        _show(c, 'name', name_x, y, name_w, tag)
        _words(c, '游戏名', name_x, 489, 37, OCEAN, 195, tag*arrive(t, .12, .43))
    if initial > .001:
        c.save()
        c.clipRRect(sk.RRect.MakeRectXY(R(scene_x-scene_w/2, y-scene_h/2,
                                            scene_w, scene_h), 26, 26), True)
        progress = max(0., min(1., (t-5.60)/(796/60-5.60)))
        frame = int((reel('0-sea-mid').count-1)*progress)
        picture = _coast(frame)
        width = max(scene_w, scene_h*16/9)
        pic(c, picture, scene_x-width/2, y-width*9/32, width, width*9/16, initial)
        c.restore()
    _words(c, '服务器', 468, 489, 37, JADE, 205, tag*initial)
    if initial > .01 and tag > .001:
        live = initial*tag
        line(c, (186, y), (235, y), alpha(OCEAN, live), 6)
        line(c, (308, y), (362, y), alpha(JADE, live), 6)
        line(c, (235, y), (308, y), alpha(JADE, live), 6, connected)
        for side in (-1, 1):
            v = live*(1.-connected)
            line(c, (271-14, y+side*14), (271+14, y-side*14), alpha(WARM, v), 6)
        for launch in (1.62, 2.77, 3.97, 5.10):
            p = glide((t-launch)/1.18)
            if 0 < p < 1:
                life = live*min(1., p*10, (1-p)*10)
                dot(c, mix(185, 235 if launch < 5 else 360, p), y, 11,
                    alpha(OCEAN if launch < 5 else JADE, life), alpha(white, life), 2)
    _words(c, '离线账号也能进本服', 305, 529, 34, JADE, 522, glide((enter-.54)/.46))
    _phase(c, t, [(0, 2.68, '可以不用微软登录'),
                  (2.68, 4.85, '离线指的是账号方式'),
                  (4.85, 7.56, '下载、联机都要网络'),
                  (7.56, 10.14, '弹出候选词，按 Esc 收起'),
                  (10.14, 13.81, '用原角色时，名字大小写也要一致')],
           607, 35, TEXT, weight='Medium')
    _hand(c, t, _envelope(t, 0, 2.29, .33), (1.11,))
    _hand(c, t, _envelope(t, 6.74, 8.18, .27), (7.21333,))


def _standard(c, t, h, hm):
    launcher = 'HMCL' if hm else 'PCL2'
    tone = JADE if hm else OCEAN
    _words(c, '标准包  /  导入示意', 36, 65, 32, tone, 498, arrive(t, 0, .52), 'l')
    _phase(c, t, [(0, 2.28, '先打开「查看」'),
                  (2.28, 5.96, '勾选「文件扩展名」'),
                  (5.96, 8.75, '认准文件名末尾'),
                  (8.75, 13.68, '整包交给 '+launcher)],
           136, 44, DEEP, 305, 555)

    # Two related routes, water and air. Both carry a single unopened unit.
    # The boat comes from 312 at its real source rate. The glider is the
    # cardboard delivery item from 321. Keep the original pixel artwork.
    zoom = glide((t-3.75)/1.87)
    send = glide((t-8.32)/3.03)
    carry = 'glider' if hm else 'boat'
    distance = 332.
    x0, x1 = 140., 472.
    x = mix(305., x0, zoom)+distance*send
    size = mix(247 if hm else 315, 157 if hm else 196, zoom)
    y = 328+22*zoom
    if hm:
        y += -65*sin(pi*send)-8*sin(1.95*t)
    base = 447.
    if zoom > .001:
        # A dotted guide goes solid behind the physical object as it arrives.
        for k in range(1, 16):
            a = k/16.
            height = 42*sin(pi*a) if hm else 0.
            dot(c, x0+distance*a, base-height, 4.3,
                alpha(rgb(TEXT, tone, .32), zoom*.53))
        steps = [(x0+distance*j/32., base-(42*sin(pi*j/32.) if hm else 0.))
                 for j in range(33)]
        curve(c, steps, alpha(tone, zoom), 4.5, send)
        dot(c, x0, base, 10, alpha(tone, zoom))
        dot(c, x1, base, 10, alpha(rgb(white, tone, send), zoom),
            alpha(tone, zoom), 4)
        _words(c, '下载', x0, 512, 39, TEXT, 223, zoom)
        _words(c, launcher, x1, 512, 39, tone, 208, zoom)
    # Track the load itself through the hand-over. This annotation means
    # "the archive", not a second unpacking step inside the launcher.
    key = arrive(t, 5.08, .55)
    _words(c, '整个 ZIP', x, y-96 if hm else y-90, 32, tone, 221, key)
    _words(c, '一整包，不拆开', 305, 535, 39, tone, 518,
           _envelope(t, .29, 4.17, .42))
    sh = .128*(1.-.35*sin(pi*send))
    shade(c, x, 447-11*zoom, 148-45*zoom, 23, sh)
    _show(c, carry, x, y, size, arrive(t, .09, .55),
          min(810, round(t*60)) if not hm else 119)

    # Match the instant at which the extension becomes visible on the desktop.
    lift = arrive(t, 6.45, .66)
    yy = h-150
    a = measure('CurseForge', 43, 'Bold')
    b = measure('.zip', 43, 'Bold')
    join = 305+(a-b*lift)*.5
    _words(c, 'CurseForge', join, yy, 43, DEEP, 350, arrive(t, .45, .56), 'r')
    _words(c, '.zip', join, yy, 43, tone, 120, lift, 'l')
    line(c, (join+3, yy+15), (join+b, yy+15), tone, 5, lift)
    _phase(c, t, [(0, 2.47, '从下载记录打开文件夹'),
                  (2.47, 6.06, 'Windows 11 在「查看」下找「显示」'),
                  (6.06, 9.18, '不用另装 CurseForge 软件'),
                  (9.18, 13.64, '找「安装整合包」' if hm else '找「导入整合包」')],
           h-69, 34, TEXT, weight='Medium')


def draw(pl,b,c,fr):
    """Only four source shots. Return False for every untouched frame."""
    i=pl.i
    ep=getattr(i,'episode','')
    if _SHOTS.get(ep)!=(i.ch,i.index):
        return False
    import cinema
    from pc_guide_scenes import standard

    t=fr/60
    archive=ep in ('03','04')
    x=1304 if archive else 1240
    width=552 if archive else 614
    height=676
    scale=width/610
    c.clear(white)
    c.save()
    try:
        # Draw the actual screen first with a full canvas. A complex clip
        # during the capture itself can perturb image sampling in Skia.
        if archive:
            standard(pl,c,fr)
        else:
            cinema.route(pl,c,fr)
        # Replace only the companion notes. Never touch the recorded
        # controls, event highlights, episode header or caption lane.
        c.save()
        try:
            c.clipRect(R(1287 if archive else 1217,130,716,755))
            mat.bed(c,i.ch,t)
        finally:
            c.restore()
        q=arrive(t,-.1,.68)
        y=153+(1-q)*26
        mat.card(c,x,y,width,height,28,white,q,1.03)
        c.clipRRect(sk.RRect.MakeRectXY(R(x,y,width,height),28,28),True)
        save(c,x,y,scale,0,q)
        try:
            h=height/scale
            _backdrop(c, PLUM if archive else JADE, h)
            if ep=='02':
                _portable(c,t,h)
            elif ep=='02B':
                _connection(c,t,h)
            else:
                _standard(c,t,h,ep=='04')
        finally:
            c.restore()
    finally:
        c.restore()
    subtitle(c,i,fr,False)
    return True
