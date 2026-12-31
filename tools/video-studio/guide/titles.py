"""Hand-drawn routes and chapter clocks, common to the independent lessons."""

from routes import *
from lesson_ids import tag
from pen import *
from caption import hand, band
from shore import Rush
from studiofilm import of, leg
import folio as mat
import choreography as _motion


def bed(c, movie, film, t, dur, back=False):
    # An unbroken shot of the actual server; leave terrain in view.
    name = film.scene
    total = (movie.n - 2) / movie.fps
    right = max(0, total - dur) if back else 0
    fr = right + min(1, total / dur) * t
    frame = movie(fr * movie.fps)
    k = herm((t + 0.23) / (dur + 0.23))
    zoom = 1.085 - 0.052 * k if back else 1.04 + 0.063 * k
    dx = (1 - zoom) * W * (0.5 + 0.18 * (1 - k))
    of(c, frame, dx, (1 - zoom) * H * 0.48, W * zoom, H * zoom)
    # A moving filament joins the two cards; it never crosses type.
    turning = 37 * math.sin(t * 0.69)
    wire = [
        (-42, 260 + turning),
        (204, 584 + turning, 389, 77, 675, 342),
        (958, 612, 878, 841, 1210, 812),
        (1580, 786 + turning, 1682, 353, 2038, 343),
    ]
    leg(c, wire, t, 2.35, 0xFFE8FFFF, 14, 0.01, 1.15)
    leg(c, wire, t, 2.15, 0xFF23BED0, 6, 0.16, 1.11)
    leg(c, wire, t, 3.9, 0xFFFFFFFF, 8, 4.21, 0.72)
    leg(c, wire, t, 3.9, 0xFF75E5DA, 4, 4.33, 0.7)


def signal(c, x, y, w, color, u):
    q = _motion.action(u, 0.06, 1.11)
    mat.rule(c, x, y, w, mat.pair(color, white, 0.78), q, 3)
    mat.rule(c, x, y - 1, min(191, w * 0.4), color, _motion.action(u, 0.21, 1.1), 6)


def interval_label(c, n, theme, x, y, appear=1, sz=36):
    box(c, x, y, 139, 63, 17, alpha(mat.pair(theme, white, 0.895), appear))
    centered(c, tag(n) + " 集", x + 69.5, y + 31, sz, theme, "Bold", 119, appear)


def index_panel(c, film, t, dur):
    theme = mat.accents[film.color]
    win = _motion.arrive(t, 0.23, 0.82)
    side = 1022 + 160 * (1 - win)
    top = 127 + 58 * (1 - win)
    w = 818
    h = 665
    if win < 0.001:
        return
    mat.card(c, side, top, w, h, 37, white, win, 1.5)
    _motion.words(
        c, tx, t, "本集索引", side + 53, top + 92, 53, mat.deep, "Bold", "l", 302, op=win, wait=0.30
    )
    _motion.words(
        c,
        tx,
        t,
        "拖动进度条到对应时间",
        side + w - 45,
        top + 87,
        30,
        mat.slate,
        "Medium",
        "r",
        385,
        op=win,
        wait=0.38,
        lift=6,
        dx=11,
    )
    signal(c, side + 51, top + 129, w - 102, theme, t - 0.38)
    y = top + 196
    for j, (n, label) in enumerate(film.points):
        age = t - 0.59 - j * 0.145
        q = _motion.arrive(age, 0, 0.54)
        x = side + 52 + 27 * (1 - q)
        op = win * q
        row = y + j * 98 + 11 * (1 - q)
        box(c, x, row - 33, 156, 66, 16, alpha(mat.pair(theme, white, 0.905), op))
        centered(
            c, short(n), x + 78, row, 38, theme, "Bold", 138, op * _motion.arrive(age, 0.035, 0.29)
        )
        _motion.words(
            c,
            tx,
            age,
            label,
            x + 197,
            row + 14,
            39,
            mat.deep,
            "Medium",
            "l",
            w - 288,
            op=op,
            wait=0.07,
            lift=5,
            dx=10,
        )
        if j < 4:
            line(c, (x + 192, row + 48), (side + w - 53, row + 48), alpha(0xFFDFE8EF, op), 2.2, q)


def show(c, film, fr, movie):
    if film.no:
        from episodes import opening

        return opening(c, film, fr, movie)
    t = fr / 60
    dur = film.intro / 60
    bed(c, movie, film, t, dur)
    if not film.no:
        return catalogue(c, film, t)
    th = mat.accents[film.color]
    left = 80 - 122 * (1 - herm(t / 0.80))
    y = 399 + 105 * (1 - herm(t / 0.82))
    w = 866 if film.no else 789
    h = 393
    q = gate(t, 0.06, 0.59)
    mat.card(c, left, y, w, h, 37, white, q, 1.45)
    mark(c, left + 46, y + 39, 272, t - 0.12, q, 1.45)
    interval_label(c, film.no, th, left + w - 194, y + 43, q)
    signal(c, left + 53, y + 142, w - 106, th, t - 0.07)
    hand(
        c, film.title, left + 51, y + 262, 85, (t - 0.34) / 1.12, w - 102, mat.deep, "l", q, "Bold"
    )
    tx(
        c,
        film.lead,
        left + 53,
        y + 339 + 12 * (1 - gate(t, 0.61, 1.47)),
        39,
        th,
        "Medium",
        "l",
        w - 106,
        gate(t, 0.61, 1.47),
    )
    index_panel(c, film, t, dur)
    premise = film.premise
    pic(
        c,
        band(premise),
        0,
        855,
        1920,
        225,
        gate(t, 1.68, 2.21) * (1 - gate(t, dur - 0.43, dur - 0.08)),
    )


def endlinks(c, film, fr, movie):
    if film.no:
        from returning import close_lesson

        return close_lesson(c, film, fr, movie)
    t = fr / 60
    dur = film.ends / 60
    bed(c, movie, film, t, dur, True)
    theme = mat.accents[film.color]
    q = gate(t, 0.08, 0.68)
    x = 93 - 34 * (1 - q)
    y = 341 + 77 * (1 - q)
    w = 1010
    if film.no == 0:
        rows = [
            ("09", "画面优化、地图与远景"),
            ("10", "老玩家更新与迁移"),
            ("11", "安全提示、文件校验"),
            ("12", "安装或进服出错"),
            ("13", "日志和卡顿反馈"),
        ]
        h = 702
        x = 455
        y = 147 + 52 * (1 - q)
        mat.card(c, x, y, w, h, 38, white, q, 1.42)
        hand(
            c,
            "更新、设置与排错",
            x + 61,
            y + 113,
            68,
            (t - 0.25) / 1.15,
            837,
            mat.deep,
            "l",
            q,
            "Bold",
        )
        signal(c, x + 61, y + 158, w - 122, theme, t - 0.31)
        for m, (no, txt) in enumerate(rows):
            u = gate(t, 0.56 + m * 0.16, 1.2 + m * 0.16)
            yy = y + 227 + m * 96 + (1 - u) * 16
            interval_label(c, int(no), theme, x + 65, yy - 31, u)
            tx(c, txt, x + 267, yy + 16, 45, mat.deep, "Medium", "l", 641, u)
        pic(
            c,
            band("记住集数，按需打开视频。查具体操作，可以看每集开头的时间表。"),
            0,
            855,
            1920,
            225,
            gate(t, 1.81, 2.25),
        )
        return
    mat.card(c, x, y, w, 473, 33, white, q, 1.57)
    tx(
        c,
        "第 " + film.key + " 集   /   " + film.title,
        x + 55,
        y + 84,
        38,
        theme,
        "Medium",
        "l",
        w - 110,
        q,
    )
    signal(c, x + 55, y + 120, w - 110, theme, t - 0.31)
    hand(c, film.step, x + 53, y + 228, 65, (t - 0.47) / 1.2, w - 106, mat.deep, "l", q, "Bold")
    r = gate(t, 1.15, 1.78)
    dy = 16 * (1 - r)
    interval_label(c, film.nextid, theme, x + 58, y + 276 + dy, r)
    tx(c, T[film.nextid].title, x + 226, y + 325 + dy, 46, mat.deep, "Medium", "l", 699, r)
    tx(c, "motiquies.yuchan.moe", x + 56, y + 419, 38, theme, "Bold", "l", 637, gate(t, 1.34, 1.98))
    # The same pen stroke carries the eye from the guide to the destination.
    wire = [
        (x + w, y + 310),
        (x + w + 169, y + 301, 1253, 744, 1400, 611),
        (1635, 399, 1394, 199, 2051, 212),
    ]
    leg(c, wire, t, 2.7, white, 13, 0.67, 1.54)
    leg(c, wire, t, 2.7, 0xFF39CECA, 5, 0.81, 1.48)


def preview(film, frames=(201,)):
    from PIL import Image

    b, s, c = surface()
    v = Rush("footage/" + film.scene + ".mp4")
    try:
        for z in frames:
            func = show if z > 0 else endlinks
            func(c, film, abs(z), v)
            im = Image.fromarray(b[:, :, [2, 1, 0]]).resize((896, 504), Image.Resampling.LANCZOS)
            im.save("proof/cards%02d_%d.png" % (film.no, z))
    finally:
        v.close()


def catalogue(c, f, t):
    color = mat.accents[1]
    q = gate(t, 0.07, 0.58)
    y = 57 + (1 - q) * 38
    mat.card(c, 96, y, 1728, 134, 29, white, q, 1.34)
    mark(c, 140, y + 28, 341, t - 0.11, q, 1.36)
    hand(c, "入门指南", 545, y + 89, 64, (t - 0.29) / 0.94, 421, mat.deep, "l", q, "Bold")
    tx(c, "从哪一集开始", 1769, y + 82, 42, color, "Medium", "r", 630, q)
    for s, (head, data) in enumerate(
        [
            (
                "第一次来玩",
                [
                    (1, "电脑零基础", "先学鼠标和键盘"),
                    (2, "Windows 新手安装", "电脑还没装游戏"),
                    (6, "安卓手机安装", "从手机开始"),
                    (7, "进服、绑定和登录", "装好了来这里"),
                    (8, "第一次走进世界", "移动、配方、聊天"),
                ],
            ),
            (
                "已有启动器或玩过旧版",
                [
                    (3, "用 PCL2 导入", "电脑"),
                    (4, "用 HMCL 导入", "电脑"),
                    (5, "用 Prism 导入", "电脑"),
                    (9, "画面优化与地图", "调整设置"),
                    (10, "老玩家更新与迁移", "已有游戏或存档"),
                ],
            ),
        ]
    ):
        x = 96 + s * 880 + (2 * s - 1) * 76 * (1 - herm((t - 0.24 - 0.11 * s) / 0.7))
        a = gate(t, 0.21 + s * 0.1, 0.82 + s * 0.1)
        ty = 220 + 13 * (1 - a)
        w = 848
        mat.card(c, x, ty, w, 628, 35, white, a, 1.6)
        tx(c, head, x + 44, ty + 76, 45, mat.deep, "Bold", "l", 740, a)
        signal(c, x + 42, ty + 108, w - 84, mat.accents[1 + s * 4], t - 0.42)
        for j, (num, name, desc) in enumerate(data):
            op = gate(t, 0.51 + 0.13 * j + 0.05 * s, 1.01 + 0.12 * j + 0.05 * s)
            cy = ty + 170 + 98 * j + 13 * (1 - op)
            col = mat.accents[T[num].color]
            box(c, x + 40, cy - 32, 102, 65, 17, alpha(mat.pair(col, white, 0.90), op))
            centered(c, "%02d" % num, x + 91, cy, 41, col, "Bold", 90, op)
            tx(c, name, x + 171, cy + 14, 41, mat.deep, "Medium", "l", 367, op)
            tx(c, desc, x + w - 41, cy + 11, 32, mat.slate, "Medium", "r", 238, op)
            if j < 4:
                line(c, (x + 171, cy + 48), (x + w - 47, cy + 48), alpha(0xFFDCE8EA, op), 2, op)
    pic(c, band(f.premise), 0, 855, 1920, 225, gate(t, 1.64, 2.12) * (1 - gate(t, 14.36, 14.9)))


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        preview(T[int(name)], (214, -183))
