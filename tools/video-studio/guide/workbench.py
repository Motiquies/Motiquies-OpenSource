"""One camera for the classroom desktop and the zoom. 1920 x 1080 working plane.
The locator and enlarged image are separate transforms of the very same frame.
Only the enlarged view receives a pointer. All captions sit outside the two images.
"""

from caption import *
from pathlib import Path
import json

WINDOW = json.loads((ROOT / "surround/anchors.json").read_text("utf8"))
CLOSE = (974, 166, 883, 444)
CENTRE = (1415.5, 727)


def window_title(frame):
    n = Path(frame.file).stem
    if n in {"neo4", "pclgame", "hmstep6", "hmlang3"}:
        return "Minecraft"
    if n in {"settings", "about", "appsettings"}:
        return "Windows 设置"
    if n in {"protection", "history"}:
        return "Windows 安全中心"
    if n in {"proofcommand", "proofresult"}:
        return "Windows PowerShell"
    if n == "proofstart":
        return "运行"
    if n == "chooser":
        return "打开方式"
    if n == "script":
        return "启动脚本"
    if n == "endroutes":
        return "Windows 防火墙"
    if n.startswith("hm"):
        return "HMCL"
    if n.startswith(("prism", "pzh", "popen")):
        return "Prism Launcher"
    if frame.item.style == "pc":
        return "PCL2 启动器"
    if n.startswith("safe-"):
        return "360 安全卫士"
    return "文件资源管理器"


def window_location(frame):
    x, y, w, h = frame.src
    if frame.file.endswith("/neo4.png"):
        return (528, 262, 864, 514)
    if frame.file.endswith("/two-files.png"):
        return (100, 60, 882, 247)
    return x, y, w, h


def crop_label(frame, k):
    return ["单击", "双击", "右键单击", "在这里查看", "核对这里", "向上滑", "拖动"][
        ("click", "double", "right", "point", "read", "up", "drag").index(frame.marks[k].action)
    ]


def insert_pose(frame, r):
    x, y, w, h = r
    a, b, W0, H0 = CLOSE
    # A centred magnifier also admits entire paths and wide settings.
    s = min(4.15, (W0 - 84) / w, (H0 - 85) / h)
    if frame.key in ((3, 16), (3, 19)):
        s = min(2.23, s)
    if frame.key == (3, 25):
        s = min(2.55, s)
    if frame.key == (3, 24):
        s = min(3.35, s)
    return (
        s,
        max(a + W0 - frame.width * s, min(a, a + W0 * 0.5 - (x + 0.5 * w) * s)),
        max(b + H0 - frame.height * s, min(b, b + H0 * 0.50 - (y + 0.5 * h) * s)),
    )


def detail(frame, t, k):
    # The first view opens out of the marked full screen without two competing controls.
    dest = insert_pose(frame, frame.focus[k])
    if not k:
        return dest
    j = t - frame.ticks[k]
    q = herm(j / 0.93)
    origin = insert_pose(frame, frame.focus[k - 1])
    # Geometric panning follows the actual UI, with no residual drift while the mouse is down.
    return tuple(mix(v0, v1, q) for v0, v1 in zip(origin, dest))


def settle(frame, t, k, prior):
    # Stay in place across consecutive desktop views. No extra zoom when changing menus.
    stays = prior is not None and prior.desk
    u = 1 if stays else herm((t - 0.63) / 1.25)
    w = mix(1144, 816, u)
    x = mix(960, 457, u) - w * 0.5
    y = mix(397, 395, u) - w * (9 / 32)
    return (w / 1920, x, y), u


def loupe_opacity(frame, r, age, left, k):
    x, y, w, h = r
    a, b, W0, H0 = CLOSE
    inside = min(x - a, a + W0 - x - w, y - b, b + H0 - y - h)
    return gate(inside, 4, 24) * gate(age, 0.43 if k else 0.08, 0.79 if k else 0.45)


def amber_tone(frame):
    return frame.dark or frame.key in ((3, 16), (3, 18), (3, 19))


def hardware(c, x, y, w, q=1):
    h = w * 9 / 16
    # Slim 16:9 monitor with a foot kept below every captured taskbar.
    s = w / 816
    cx = x + w * 0.5
    shade(c, cx, y + h + 108 * s, 233 * s, 19 * s, 0.12 * q)
    form(
        c,
        [
            (cx - 37 * s, y + h + 8 * s),
            (cx + 37 * s, y + h + 8 * s),
            (cx + 42 * s, y + h + 86 * s),
            (cx - 41 * s, y + h + 86 * s),
        ],
        alpha(ice, q),
        alpha(blue, q),
        2.5,
    )
    box(
        c,
        cx - 146 * s,
        y + h + 87 * s,
        292 * s,
        17 * s,
        8 * s,
        alpha(white, q),
        alpha(blue, q),
        2.8,
    )
    box(
        c,
        x - 14 * s,
        y - 14 * s,
        w + 28 * s,
        h + 43 * s,
        18 * s,
        alpha(white, q),
        alpha(charcoal, q),
        3,
    )
    box(c, x - 4 * s, y - 4 * s, w + 8 * s, h + 8 * s, 6 * s, alpha(pale, q), alpha(blue, q), 1.5)
    dot(c, x + w - 22 * s, y + h + 14 * s, s * 4.1, alpha(teal, q))


# MONITOR
def present(c, frame, p, t, k, prev):
    import live as a

    a.background(c)
    old = prev is not None and prev.desk
    pose, u = settle(frame, t, k, prev)
    s, x, y = pose
    w0 = 1920 * s
    h0 = 1080 * s
    hardware(c, x, y, w0)

    def native_view(pos, bounds):
        q, x0, y0 = pos
        c.save()
        c.clipRect(R(*bounds))
        pic(c, frame.file, x0, y0, 1920 * q, 1080 * q)
        a.room_action(c, frame, pos, t)
        c.restore()

    native_view(pose, (x, y, w0, h0))
    age, left, span, lead = a.timing_for(frame, t, k, prev)
    r = a.place(p, frame.focus[k])
    rx, ry, rw, rh = rr = a.place(pose, frame.focus[k])
    name = window_title(frame)
    ink0 = 0xFFFFC755 if amber_tone(frame) else 0xFF007481
    mag = a.box_op(frame, k, r, age, left)
    opaque = 1 if old else gate(t, 0.97, 1.82)
    q = gate(t, 0, 0.50) if not old or window_title(prev) != name else 1
    if u > 0:
        hand(c, name, 457, 103, 47, u * 1.08, 780, ink, "c", q, "Bold")
        hand(c, "完整桌面", 457, 826, 38, u * 1.3, 780, teal, "c", u)
    # Mark the physical desktop location in the original coordinate system, including the taskbar.
    show = gate(age, 0.08, 0.38) * gate(left, 0.12, 0.45)
    if k == 0 and frame.key in a.CHANGES:
        show *= gate(left, 0.43, 0.83)
    if show > 0:
        xi = max(x + 3, rx - 6)
        yi = max(y + 3, ry - 5)
        wi = min(rx + rw + 6, x + w0 - 3) - xi
        hi = min(ry + rh + 5, y + h0 - 3) - yi
        c.save()
        c.clipRRect(sk.RRect.MakeRectXY(R(xi, yi, wi, hi), 3, 3), sk.ClipOp.kDifference, True)
        box(c, x, y, w0, h0, 0, alpha(0xFF0A3052, 0.135 * show))
        c.restore()
        box(c, xi, yi, wi, hi, 4, None, alpha(white, 0.96 * show), 5.1, show)
        box(c, xi, yi, wi, hi, 4, None, alpha(ink0, show), 2.05, show)
    if opaque < 0.001:
        return
    bx, by, bw, bh = CLOSE
    # Relay a short stroke through the gutter only. No leader over any app pixel.
    if u > 0.997:
        z = out((age + 0.24) / 0.91)
        ymid = clip_y(ry + rh * 0.5)
        stem = [(887, ymid), (930, ymid, 912, 391, 955, 391)]
        curve(c, stem, alpha(teal, show * opaque), 3.2, z)
        dot(c, 887, ymid, 5.7, alpha(teal, show * opaque), None, 0, z)
        dot(c, 955, 391, 6, alpha(teal, show * opaque), None, 0, gate(z, 0.82, 1))
    # Reveal the magnified image independently, without occupying the subtitle lane.
    c.save()
    if opaque < 0.999:
        c.clipRRect(
            sk.RRect.MakeRectXY(R(bx - 7, by - 7, (bw + 14) * opaque, bh + 14), 18, 18), True
        )
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(*CLOSE), 15, 15), True)
    native_view(p, CLOSE)
    if frame.key in ((3, 16), (3, 18), (3, 19)):
        # An enlarged transcription sits below the original line, never on the cursor or the hash.
        q = gate(t, 1.52, 2.31)
        z = 0xFFE2F6FF
        hi = 0xFFFFD179
        if q:
            box(c, bx + 11, 470, bw - 22, 128, 11, alpha(0xFF123F6B, 0.99 * q))
            if frame.key == (3, 19):
                h = "5EEA8BBE6C4153FF34B795F984023EF7BFD23AFCB83C3BFF0F2941C4BF034CD6"
                for j in range(8):
                    x = bx + 133 + 205 * (j % 4)
                    y = 522 + 55 * (j // 4)
                    p0 = (t - 2.7) / max(0.86, (frame.length - 3.75) / 8) - j
                    v = gate(p0, -0.19, 0.1) * (1 - gate(p0, 0.92, 1.19))
                    tx(
                        c,
                        h[8 * j : 8 * j + 8],
                        x,
                        y,
                        38,
                        hi if v > 0.24 else z,
                        "Medium",
                        "c",
                        194,
                        q * gate(t, 1.65 + 0.067 * j, 2.1 + 0.067 * j),
                    )
                    if v:
                        line(c, (x - 88, y + 9), (x + 88, y + 9), alpha(hi, v * q), 4.3)
            elif frame.key == (3, 16):
                hand(
                    c,
                    "Get-FileHash -Algorithm SHA256 -LiteralPath",
                    1416,
                    553,
                    41,
                    (t - 1.65) / 0.76,
                    824,
                    z,
                    "c",
                    q,
                )
            else:
                hand(
                    c,
                    '-LiteralPath  "你的文件完整路径"',
                    1416,
                    524,
                    42,
                    (t - 1.63) / 0.67,
                    810,
                    z,
                    "c",
                    q,
                )
                hand(
                    c,
                    "用刚复制的路径，保留首尾双引号",
                    1416,
                    578,
                    35,
                    (t - 2.15) / 0.68,
                    790,
                    hi,
                    "c",
                    q,
                )
    if mag > 0.001:
        xx, yy, ww, hh = r
        c.save()
        c.clipRRect(
            sk.RRect.MakeRectXY(R(xx - 3, yy - 3, ww + 6, hh + 6), 6, 6),
            sk.ClipOp.kDifference,
            True,
        )
        box(c, *CLOSE, 0, alpha(0xFF0A1E35, 0.113 * mag))
        c.restore()
        a.atom(c, *r, age - 0.11, mag, ink0)
        cursor = a.indicator(frame, k, p, r, age, left, span, lead, mag)
        if cursor:
            a.guide_cursor(c, *cursor)
    c.restore()
    box(c, *CLOSE, 15, None, alpha(0xFF5E879D, 0.74), 1.6)
    c.restore()
    name, qual = a.subcue(frame.item, k, t, len(frame.marks))
    dot(c, bx + 26, 89, 18, None, alpha(teal, opaque), 4.25)
    line(c, (bx + 39, 102), (bx + 55, 117), alpha(teal, opaque), 4.7)
    tx(c, "局部放大", bx + 76, 106, 44, ink, "Medium", "l", 274, opaque)
    tx(c, crop_label(frame, k), bx + bw - 5, 103, 37, teal, "Medium", "r", 435, opaque * show)
    pos, at, name, qual, elapsed, mw, aa, hint = a.target_label(
        frame, k, t, r, age, left, span, lead
    )
    if aa > 0.001:
        # Caption well separated from the detail. No moving text passes over the desktop.
        xx, yy = at
        hand(c, name, xx, yy - 8, 58, elapsed / 0.69, 830, ink, "c", aa, "Bold")
        if hint:
            helptext, clock, length = hint
            z = gate(clock, -0.14, 0.47)
            hand(c, qual, xx, yy + 64, 43, (elapsed - 0.16) / 0.71, 850, teal, "c", aa * (1 - z))
            if z:
                hand(c, helptext, xx, yy + 64, 43, (clock + 0.03) / 0.56, 850, teal, "c", aa * z)
        else:
            hand(c, qual, xx, yy + 64, 43, (elapsed - 0.12) / 0.68, 850, teal, "c", aa)


def clip_y(y):
    return min(596, max(169, y))


# CLOSEUP
