"""Guide-only cut. Two unsplit Windows takes, followed by one unbroken walk at the seafront."""

from titles import *
from care import revise, marked
from caption import cue_card
from choreography import arrive, glide, settle, words, action
from cinema import camera, aspect, blendpose, picture, place, atom, inside
from render import expose, writer, probe, native
import os

SLOTS = [0, 960, 1498, 2052, 2606, 3160, 3822, 4428]
CLIPS = [
    ("欢迎来到 Motiquies", "海滨启程", "欢迎来到 Motiquies"),
    ("电脑零基础", "01", "鼠标和键盘都还不熟？第 01 集会和你一起按，先在自己电脑上找到设置。"),
    (
        "电脑或安卓安装",
        "02 至 06",
        "在电脑上，先看自己用哪个启动器。用安卓手机的朋友，直接看第 06 集。",
    ),
    ("和朋友在海滨见面", "07 至 09", "怎么进服、查配方、看懂画框里的字？从第 07 集开始。"),
    (
        "回到原来的世界",
        "10 至 13",
        "换电脑、更新游戏或卡在半路？从这里找备份方法和出错时的处理办法。",
    ),
    ("分集总目录", "按需查阅", "可以暂停看目录。每集开头还有时间表，按你需要的内容跳着看。"),
]


CLIPS = [(name, tag, revise("00", sub)) for name, tag, sub in CLIPS]


def listing():
    meta = []
    subs = []
    index = []
    for j, ((title, tag, msg), start, end) in enumerate(zip(CLIPS, SLOTS, SLOTS[1:])):
        meta.append((start, title))
        cap = (405, 625, msg) if not j else (start + 44, end - 13, msg)
        subs.append(cap)
        index.append(dict(title=title, t=start, e=end, tag=tag, caps=[cap]))
    from returning import captions

    extra = [(SLOTS[-2] + a, SLOTS[-2] + b, m) for a, b, m in captions(0)]
    meta.append((SLOTS[-2], "选好第一集"))
    subs.extend(extra)
    index.append(dict(title="选好第一集", t=SLOTS[-2], e=SLOTS[-1], tag="路线", caps=extra))
    return meta, subs, index


def ticker(c, k, t, L, theme):
    x = 76
    y = 54
    w = 1768
    q = arrive(t, 0, 0.51)
    dy = 16 * (1 - q)
    mat.card(c, x, y + dy, w, 111, 25, white, q, 1.06)
    mark(c, x + 34, y + 24 + dy, 260, t - 0.05, q, 0.81)
    tx(c, "入门指南", x + 337, y + 70 + dy, 42, mat.deep, "Bold", "l", 207, q)
    tx(c, "从哪一集开始", x + w - 36, y + 68 + dy, 35, theme, "Medium", "r", 302, q)
    for j, s in enumerate(["电脑入门", "安装", "进服", "更新与排错", "目录"]):
        wid = 192 if j != 3 else 235
        u = x + 565 + 184 * j + (49 if j > 3 else 0)
        ink = arrive(t, 0.045 * j + 0.025, 0.34)
        if j == k - 1:
            box(c, u, y + 24 + dy, wid - 21, 62, 16, alpha(mat.pair(white, theme, 0.10), q * ink))
        centered(
            c,
            s,
            u + (wid - 21) / 2,
            y + 54 + dy + 7 * (1 - ink),
            34,
            theme if j == k - 1 else mat.slate,
            "Bold" if j == k - 1 else "Medium",
            wid - 52,
            q * ink,
        )
    mat.rule(c, x + 32, y + 107, w - 64, theme, 0.66 * sat(t / L) + 0.34 * glide(t / L), 4)


def ins(c, x, y, label, col, t, wait=0, maxw=583):
    a = arrive(t, wait, 0.47)
    tx(c, label, x, y + 18 * (1 - a), 39, col, "Medium", "l", maxw, a)


def nugget(c, x, y, key, word, col, t, delay=0, w=610):
    op = arrive(t, delay, 0.55)
    k = 129
    top = y + 19 * (1 - op)
    box(c, x, top, k, 68, 18, alpha(mat.pair(col, white, 0.894), op))
    centered(c, key, x + k / 2, top + 34, 39, col, "Bold", k - 13, op)
    words(
        c,
        tx,
        t,
        word,
        x + k + 31,
        top + 49,
        44,
        mat.deep,
        "Medium",
        "l",
        w - k - 34,
        op=op,
        wait=delay + 0.085,
        lift=6,
        dx=10,
    )


def sub(c, k, t, L):
    text = CLIPS[k][2]
    cue_card(c, text, t if marked(text) else t - 0.37, L - t - 0.10)


import space as st
from studiofilm import pullout


def desk_part(c, idx, t, L, feeds):
    a, b, trees = feeds
    m = mat.accents[2 if idx == 1 else 4]
    q = arrive(t, 0.26, 0.99)
    cam1 = st.deskview(70, 115, 855, 0.008)
    if idx == 1:
        when = max(0, t - 0.17)
        x = 1307 + (1 - q) * 370
        cam = st.interpolate(herm((t - 0.74) / 1.02), st.DESK, cam1)
        v = a(when * a.fps)

        def draw(z):
            rr = gate(t, 5.94, 6.29) * (1 - gate(t, 6.51, 6.78))
            if rr:
                atom(z, 295, 205, 205, 61, t - 5.9, rr, m)

        st.world(c, v, trees(t * trees.fps * 0.34), cam, draw=draw, fixed=t > 1.88)
        if t < 0.75:
            c.saveLayerAlpha(None, round(255 * (1 - gate(t, 0.04, 0.65))))
            pullout(c, 2.6 + t)
            c.restore()
        words(
            c, tx, t, "从桌面出发", 65, 78, 46, mat.deep, "Bold", "l", 600, op=q, wait=0.31, dx=-14
        )
        mat.card(c, x - 44, 158, 589, 634, 31, white, q, 1.1)
        hand(c, "01   电脑零基础", x, 254, 55, (t - 0.33) / 0.78, 507, mat.deep, "l", q, "Bold")
        signal(c, x, 293, 493, m, t - 0.3)
        ins(c, x, 360, "从按键开始，学会点选", mat.slate, t, 0.77, 495)
        # The key labels rise from the physical keyboard on the desk.
        for j, (cap, top) in enumerate([("Win", 1.36), ("I", 1.81)]):
            z = gate(t, top - 0.45, top - 0.03)
            b = gate(t, top, top + 0.14) * (
                1 - gate(t, 2.26 + 0.15 * (1 - j), 2.42 + 0.15 * (1 - j))
            )
            xx = x + [0, 274][j]
            yy = 411 + 9 * b
            wid = [189, 132][j]
            box(c, xx, 428, wid, 107, 24, alpha(0xFFC3D8E4, z))
            box(
                c,
                xx,
                yy,
                wid,
                107,
                24,
                alpha(mat.pair(0xFFE6F3FA, 0xFF40DFBF, b), z),
                alpha(m, z),
                3,
            )
            centered(c, cap, xx + wid * 0.5, yy + 53, 58, mat.deep, "Bold", wid - 18, z)
        centered(c, "+", x + 231, 463, 54, mat.slate, "Medium", 55, gate(t, 1.1, 1.46))
        ins(c, x, 608, "打开电脑设置", m, t, 2.18, 491)
        ins(c, x, 689, "还会学到双击、右击", mat.deep, t, 3.63, 490)
        ins(c, x, 748, "和解压下载好的文件", mat.deep, t, 4.02, 490)
        st.connector(c, (928, 313), (x - 45, 287), t, m, 1.24)
    else:
        # Follow the teal line to the phone. It turns as a rigid body before camera approach.
        u = herm((t - 3.35) / 2.63)
        turn = herm((t - 3.73) / 1.76)
        cell = st.cellpose(turn, u)
        final = st.deskview(169, 242, 882)
        begin = st.quadmap(st.DESK, cam1)
        start = [tuple(begin.mapXY(*p)) for p in st.screenrect(cell)]
        if u < 0.00001:
            warp = begin
        else:
            src = st.screenrect(st.cellpose(1, 1))
            proj = st.quadmap(src, final)
            boxmap = [tuple(proj.mapXY(*z)) for z in st.DESK]
            # Camera interpolation with no independent warping of the physical models.
            warp = st.quadmap(st.DESK, st.interpolate(u, cam1, boxmap))
        ph = loadpic("stills/shot-06-28.png")
        st.world(
            c,
            b((0.29 + t) * b.fps),
            trees((t * 0.22 + 2.86) * trees.fps),
            turn=turn,
            lift=u,
            face=ph,
            warp=warp,
        )
        show = arrive(t, 0, 0.57)
        x = 1305 + 39 * (1 - show)
        mat.card(c, x - 42, 169, 616, 639, 33, white, show, 1.07)
        hand(c, "第一次安装", x, 265, 59, t / 0.73, 540, mat.deep, "l", show, "Bold")
        signal(c, x, 302, 529, m, t - 0.1)
        nugget(c, x, 350, "02", "Windows 新手", m, t, 0.17, 527)
        nugget(c, x, 461, globals().get("DESKTOP_RANGE", "03–05"), "已有启动器", m, t, 0.52, 527)
        ins(c, x + 12, 587, globals().get("DESKTOP_APPS", "PCL2  ·  HMCL  ·  Prism"), mat.slate, t, 0.88, 494)
        nugget(c, x, 661, "06", "安卓手机", mat.sea, t, 3.86, 527)
        if t < 3.27:
            leg(c, [(929, 331), (1010, 331, 1130, 380, 1261, 380)], t, 0.81, m, 5, 0.17, 2.09)
        if t >= 5.87:
            st.connector(c, (1172, 529), (1262, 689), t, mat.sea, 5.93)
    sub(c, idx, t, L)


def walk(c, idx, t, L, world):
    u = t + (0 if idx == 3 else (SLOTS[3] - SLOTS[2]) / 60)
    v = world(min(world.n - 2, round(u / ((SLOTS[4] - SLOTS[2]) / 60) * (world.n - 2))))
    of(c, v, 0, 0, W, H)
    a = arrive(t, 0.16, 0.71) * settle((L - 0.05 - t) / 0.59)
    if idx == 3:
        head = "和大家在海滨见面"
        accent = mat.accents[7]
        phrases = [
            ("07", "第一次进服", "绑定和登录"),
            ("08", "第一次走动", "移动、聊天、查配方"),
            ("09", "让画面更流畅", "优化设置和地图"),
        ]
    else:
        head = "想回到原来的世界"
        accent = mat.accents[11]
        phrases = [
            globals().get("RETURN_STEP", ("10", "更新或换设备", "备份和迁移")),
            globals().get("RETURN_RETRY", ("11", "遇到安全提示", "检查文件和来源")),
            globals().get("RETURN_IMPORT", ("12–13", "卡住或闪退", "排查和反馈")),
        ]
    x = 72 - 111 * (1 - a) if idx == 3 else 1108 + 100 * (1 - a)
    y = 126 + 72 * (1 - a)
    mat.card(c, x, y, 739, 679, 37, white, a, 1.37)
    if a > 0.001:
        hand(c, head, x + 47, y + 105, 63, (t - 0.28) / 1, 640, mat.deep, "l", a, "Bold")
        signal(c, x + 47, y + 150, 640, alpha(accent, a), t - 0.27)
        for j, (k, word, desc) in enumerate(phrases):
            tm = t - 1 - j * 1.7
            r = action(tm, -0.25, 0.61) * a
            vy = y + 234 + 151 * j + (1 - r) * 23
            if not r:
                continue
            box(c, x + 44, vy - 26, 151, 67, 19, alpha(mat.pair(accent, white, 0.9), r))
            centered(c, k, x + 120, vy + 8, 41, accent, "Bold", 136, r)
            words(
                c,
                tx,
                tm,
                word,
                x + 234,
                vy + 8,
                47,
                mat.deep,
                "Bold",
                "l",
                448,
                op=r,
                wait=-0.17,
                dx=9,
                lift=4,
            )
            words(
                c,
                tx,
                tm,
                desc,
                x + 234,
                vy + 67,
                37,
                mat.slate,
                "Medium",
                "l",
                453,
                op=r,
                wait=-0.06,
                dx=8,
                lift=8,
            )
            if j < 2:
                line(
                    c,
                    (x + 120, vy + 56),
                    (x + 120, vy + 105),
                    alpha(accent, r * 0.69),
                    4,
                    gate(tm, 0.53, 1.33),
                )
            if j < 2:
                line(c, (x + 235, vy + 99), (x + 680, vy + 99), alpha(0xFFD9EBEE, r), 2.4)
        pos = x + 739 if idx == 3 else x
        sign = 1 if idx == 3 else -1
        wire = [
            (pos, y + 508),
            (pos + 123 * sign, y + 508, pos + 78 * sign, y + 250, pos + 283 * sign, y + 250),
            (pos + 655 * sign, y + 250, pos + 607 * sign, 115, pos + 1200 * sign, 50),
        ]
        leg(c, wire, t, 2.3, 0xFFFFFFFF, 11, 0.55, 1.41)
        leg(c, wire, t, 2.45, 0xFF54DACF, 6, 0.63, 1.13)
    sub(c, idx, t, L)


def directory(c, t, L, movie):
    v = movie((movie.n - 2) * t / (L + 10.1))
    of(c, v, 0, 0, W, H)
    th = mat.accents[1]
    q = arrive(t, 0.07, 0.57)
    y = 34 + (1 - q) * 25
    mat.card(c, 75, y, 1770, 127, 33, white, q, 1.52)
    mark(c, 127, y + 26, 337, t - 0.08, q, 1.06)
    hand(c, "分集目录", 544, y + 87, 61, (t - 0.18) / 0.85, 409, mat.deep, "l", q, "Bold")
    words(
        c,
        tx,
        t,
        "需要哪一段，就打开哪一集",
        1778,
        y + 80,
        39,
        th,
        "Medium",
        "r",
        653,
        op=q,
        wait=0.25,
        dx=10,
        lift=5,
    )
    tags = [
        "鼠标、键盘、电脑配置",
        "从头安装",
        "已有启动器",
        "已有启动器",
        "含英文界面",
        "Zalith 2",
        "QQ 或 Discord",
        "移动、配方、聊天",
        "流畅度与远景",
        "更新前先备份",
        "辨别拦截、校验文件",
        "安装与进服排错",
        "保留线索再求助",
        "恢复常用工具",
        "PCL2 便携版",
    ]
    for s in (0, 1):
        x = 75 + s * 900 + (s * 2 - 1) * 52 * (1 - herm((t - 0.1 * s) / 0.68))
        y = 190
        a = action(t, 0.16 + s * 0.04, 0.82)
        mat.card(c, x, y, 870, 665, 35, white, a, 1.39)
        seq = (1, 14, 2, 15, 3, 4, 5, 6) if not s else range(7, 14)
        for j, n in enumerate(seq):
            age = t - 0.43 - 0.095 * j - 0.08 * s
            p = arrive(age, 0, 0.69)
            v = y + 54 + j * 79 + 16 * (1 - p)
            th = mat.accents[T[n].color]
            box(c, x + 29, v - 27, 99, 54, 15, alpha(mat.pair(th, white, 0.91), p))
            centered(c, T[n].key, x + 79, v + 1, 40, th, "Bold", 80, p)
            words(
                c,
                tx,
                age,
                T[n].title,
                x + 159,
                v + 15,
                43,
                mat.deep,
                "Medium",
                "l",
                387,
                op=p,
                wait=0.04,
                lift=4,
                dx=6,
            )
            words(
                c,
                tx,
                age,
                tags[n - 1],
                x + 835,
                v + 13,
                33,
                mat.slate,
                "Medium",
                "r",
                267,
                op=p,
                wait=0.10,
                lift=6,
                dx=8,
            )
            if j < len(seq) - 1:
                line(
                    c,
                    (x + 160, v + 39),
                    (x + 836, v + 39),
                    alpha(0xFFD8E8ED, p),
                    2.18,
                    arrive(age, 0.14, 0.52),
                )
        if s:
            p = action(t, 1.32, 1.87)
            tx(c, "motiquies.yuchan.moe", x + 435, y + 618, 39, mat.sea, "Bold", "c", 737, p)
    sub(c, 5, t, L)


class Overview:
    def __init__(self):
        self.calls = [
            Rush(n)
            for n in [
                "reels/rsystem.mp4",
                "reels/rchoose.mp4",
                "footage/coast-13.mp4",
                "footage/coast-5.mp4",
                "footage/coast-69.mp4",
                "parts/C00.mp4",
            ]
        ]

    def draw(self, b, c, fr):
        import bisect

        idx = max(1, bisect.bisect_right(SLOTS, fr) - 1)
        t = (fr - SLOTS[idx]) / 60
        L = (SLOTS[idx + 1] - SLOTS[idx]) / 60
        if idx == 1 and globals().get("ROUTE_MAP"):
            ROUTE_MAP(c, t, L, self.calls)
        elif idx <= 2:
            desk_part(c, idx, t, L, self.calls[:3])
        elif idx <= 4:
            walk(c, idx, t, L, self.calls[3])
        elif idx == 5:
            directory(c, t, L, self.calls[4])
        else:
            from returning import tail

            span = (SLOTS[6] - SLOTS[5]) / 60
            if t <= 1.60:
                directory(c, span + t, span, self.calls[4])
            v = self.calls[4]
            tail(c, 0, t, v((v.n - 2) * (t + span) / (span + 10.1)))

    def close(self):
        for v in self.calls:
            v.close()


def sample(tlist):
    import cv2

    width = 452
    h = 254
    clips = Overview()
    b, s, c = surface()
    outframes = []
    try:
        for t in tlist:
            c.clear(white)
            clips.draw(b, c, round(60 * t))
            x = cv2.resize(b[:, :, :3], (width, h), interpolation=cv2.INTER_AREA)
            cv2.rectangle(x, (0, 0), (57, 19), (81, 61, 13), -1)
            cv2.putText(x, str(t), (3, 14), 0, 0.40, (235, 255, 255), 1, cv2.LINE_AA)
            outframes.append(x)
    finally:
        clips.close()
    if len(outframes) % 2:
        outframes.append(outframes[-1])
    cv2.imwrite(
        "proof/overview.jpg",
        np.vstack([np.hstack(outframes[i : i + 2]) for i in range(0, len(outframes), 2)]),
        [1, 94],
    )


def render0():
    clips = Overview()
    b, s, c = surface()
    n = SLOTS[-1] - 960
    tmp = PART / "S00-v2-wip.mp4"
    dest = PART / "S00.mp4"
    out = writer(tmp, 3)
    try:
        last = None
        for fr in range(960, SLOTS[-1]):
            c.clear(white)
            clips.draw(b, c, fr)
            if fr in (SLOTS[2] - 1, SLOTS[3] - 1, SLOTS[5] - 1):
                last = native(b, True)
            for k, span in ((2, 27), (3, 42), (5, 36)):
                f = fr - SLOTS[k]
                if 0 <= f < span:
                    expose(c, b, "sketch", None, last, f, span, k)
            out.stdin.write(b.data)
            if fr % 540 == 0:
                print(fr, "/", SLOTS[-1], flush=True)
    finally:
        clips.close()
        out.stdin.close()
    assert out.wait() == 0 and int(probe(tmp)) == n
    os.replace(tmp, dest)


if __name__ == "__main__":
    import sys

    if "render" in sys.argv:
        render0()
    else:
        sample([float(e) for e in sys.argv[1:]])
