"""Motion notes beside authentic footage. These are diagrams, not shell windows."""

from cinema import *
from controls import keys, badge
from pathlib import Path
import json


@lru_cache(1)
def proof():
    q = json.loads(Path("parts/local-proof/counts.json").read_text("utf8"))
    assert q["ok"] and all(q["keys"].values())
    return q


import choreography as _motion


def realcopy(pl, c, fr):
    i = pl.i
    t = fr / 60
    j, u, d = where(i, fr)
    th = mat.accents[i.ch]
    rec = proof()
    count = rec["count"]
    mat.bed(c, i.ch, t)
    # Switches move under the same combinations that the user will be pressing.
    events = [("Ctrl", 1.29, 3.11), ("V" if j else "C", 2.38, 2.81)]
    keys(c, 553, 417, 993, events, u, [k[0] for k in events])
    badge(
        c,
        554,
        690,
        947,
        "Ctrl + V" if j else "Ctrl + C",
        "粘贴到别处" if j else "复制整个文件夹",
        "新位置应在旧游戏目录以外" if j else "回到上一级，单击旧实例文件夹",
        u,
    )
    r = herm((u - 2.65) / (d - 4.31)) if j else 0
    v = rec["wave"][round((len(rec["wave"]) - 1) * r)]
    tail = gate(u, d - 1.68, d - 1.09) if j else 0
    x0 = 1115
    w = 729
    _motion.group(c, _motion.arrive(t, 0, 0.54), x=17, y=23)
    mat.card(c, x0, 171, w, 674, 32)
    _motion.words(c, tx, t, "教学实例  /  复制校验记录", x0 + 47, 243, 36, th, "Medium", wait=0.08)
    line(c, (x0 + 47, 275), (x0 + w - 47, 275), 0xFFE0ECF0, 3)
    _motion.group(c, _motion.arrive(t, 0.16, 0.4), x=-9, y=7)
    tx(c, "原件", x0 + 50, 355, 33, mat.slate, "Medium")
    tx(c, "MC-demo", x0 + 202, 360, 49, mat.deep, "Bold")
    tx(c, f"{count:,} 个文件", x0 + 203, 422, 35, mat.deep, "Medium")
    c.restore()
    path0 = [
        (x0 + 111, 388),
        (x0 + 111, 447, x0 + 124, 481, x0 + 185, 481),
        (x0 + 540, 481),
        (x0 + 620, 481, x0 + 619, 543, x0 + 619, 570),
    ]
    curve(c, path0, 0xFFD8E6ED, 8, gate(t, 0.22, 1.32))
    curve(c, path0, th, 8, r)
    _motion.group(c, _motion.arrive(t, 0.34, 0.43), x=12, y=8)
    tx(c, "副本", x0 + 50, 593, 33, mat.slate, "Medium")
    tx(c, "备份目录  /  MC-demo", x0 + 202, 595, 38, mat.deep, "Bold", "l", 454)
    tx(
        c,
        "保留原件，另选目录" if not j else f"{v[0]:,}  /  {count:,} 个文件",
        x0 + 202,
        659,
        34,
        th,
        "Medium",
    )
    c.restore()
    _motion.group(c, _motion.arrive(t, 0.41, 0.43), y=13)
    box(c, x0 + 48, 711, 632, 92, 22, mat.pair(th, white, 0.918))
    if tail > 0:
        checkmark(c, x0 + 100, 757, 20, tail, th, 6)
    centered(
        c,
        "本次全部校验一致"
        if tail > 0.14
        else "复制结束，再打开副本检查"
        if j
        else "用复制，别剪切或移动",
        x0 + 370,
        757,
        38,
        th,
        "Bold",
        552,
    )
    c.restore()
    c.restore()
    mat.head(
        c,
        i,
        i.heading,
        "整份备份要先检查剩余空间" if not j else "统计来自本次演示，数量因人而异",
        i.role,
        "复制示意",
        t,
        0,
        fr / i.frames,
    )


def tree(pl, c, fr, rows=None, folder=None, groups=None, notes=None, tag="位置示意"):
    i = pl.i
    t = fr / 60
    j, u, d = where(i, fr)
    th = mat.accents[i.ch]
    if rows is None:
        rows = [
            ("options.txt", "选项和按键"),
            ("config", "模组设置和收藏"),
            ("xaero", "地图和路标"),
            ("saves", "单人世界"),
        ]
        groups = [(0, 1, 2), (3,)]
        folder = "MC-demo"
        assert all(proof()["keys"][k] for k, v in rows)
        notes = [
            (
                "在旧实例里找",
                "先找 options.txt",
                "在同一层查看其他目录",
                "游戏应当已关闭",
                "以自己的目录为准",
            ),
            (
                "准备换设备",
                "保留单人存档",
                "原件暂时不要删",
                "联机角色随原账号保存",
                "登录时用同一身份",
            ),
        ]
    mat.bed(c, i.ch, t)
    x = 81
    y = 156
    w = 1084
    h = 696
    _motion.group(c, _motion.arrive(t, 0, 0.47), x=-19, y=12)
    mat.card(c, x, y, w, h, 31)
    tx(c, "目录示意", x + 53, y + 88, 37, th, "Medium", "l", 257)
    _motion.words(
        c,
        tx,
        t,
        folder,
        x + 286,
        y + 91,
        52,
        mat.deep,
        "Bold",
        "l",
        w - 354,
        wait=0.09,
        dx=9,
        lift=4,
    )
    n = len(rows)
    gap = 487 / n
    y0 = y + 157 + gap * 0.5
    for m, (name, desc) in enumerate(rows):
        q = _motion.arrive(t, 0.12 + 0.20 * m, 0.62)
        a = y0 + gap * m
        hot = 0.0
        for idx in range(j + 1):
            start = i.local[idx] / 60
            hq = gate(t, start + 0.14, start + 0.71)
            hot = mix(hot, 1 if m in groups[idx] else 0, hq)
        color = mat.pair(th, mat.slate, 1 - hot)
        curve(
            c,
            [
                (x + 92, y + 136 if m == 0 else a - gap - 1),
                (x + 92, a - 22),
                (x + 92, a - 7, x + 100, a, x + 115, a),
                (x + 170, a),
            ],
            alpha(color, 0.88),
            5,
            q,
        )
        if m < n - 1:
            line(c, (x + 92, a - 25), (x + 92, a), alpha(color, 0.74 * q), 5)
        if not q:
            continue
        l = x + 172 + 27 * (1 - q)
        box(
            c,
            l,
            a - gap * 0.368,
            w - 212,
            gap * 0.736,
            19,
            alpha(mat.pair(th, white, 0.966 - 0.086 * hot), q),
        )
        tx(c, name, l + 27, a + 14, 42, color, "Bold", "l", 452, q)
        _motion.words(
            c,
            tx,
            t,
            desc,
            x + w - 70,
            a + 13,
            36,
            mat.deep,
            "Medium",
            "r",
            318,
            op=q,
            wait=0.21 + 0.20 * m,
            lift=4,
            dx=5,
        )
    c.restore()
    from sequences import layout_note, A

    layout_note(c, i, u, A(None, *notes[j]), d)
    mat.head(c, i, i.heading, i.keys[min(j, len(i.keys) - 1)], i.role, tag, t, 0, fr / i.frames)


def display(pl, c, fr):
    if pl.k == (11, 2):
        return realcopy(pl, c, fr)
    if pl.k == (11, 3):
        return tree(pl, c, fr)
    raise KeyError(pl.k)


def renderer_scroll(pl, c, fr):
    # The last 224 rows of renderlist and rows 60-283 of newnames agree
    # pixel-for-pixel. Scroll only the app's content pane across that seam.
    i = pl.i
    t = fr / 60
    j, u, d = where(i, fr)
    th = mat.accents[i.ch]
    mat.bed(c, i.ch, t)
    start = loadpic("stills/shot-06-16.png")
    listing = loadpic("surround/mobile-renderlist.png")
    end = loadpic("surround/mobile-newnames.png")
    r0 = (1506, 387, 53, 54)
    wide = aspect(1600, 900)
    a = camera(1600, 900, r0, (759, 236, 841, 334))
    b = camera(1600, 900, None, (85, 279, 1157, 612))
    p = blendpose(wide, a, herm((t - 0.38) / 1.26))
    p = blendpose(p, wide, herm((t - 3.85) / 1.51))
    p = blendpose(p, b, herm((t - 5.75) / 1.63))
    shift = herm((t - 7.65) / 2.31)
    s0, x, y = p

    def drawscroll():
        q = gate(t, 3.05, 3.34)
        if q <= 0:
            return
        pic(c, listing, x, y, 1600 * s0, 900 * s0, q)
        if not shift:
            return
        c.save()
        c.clipRect(R(x + 145 * s0, y + 60 * s0, 1455 * s0, 840 * s0))
        delta = 616 * shift
        pic(c, listing, x, y - delta * s0, 1600 * s0, 900 * s0)
        cut = 190
        pic(
            c,
            end,
            x,
            y + (616 + cut - delta) * s0,
            1600 * s0,
            (900 - cut) * s0,
            1,
            (0, cut, 1600, 900 - cut),
        )
        c.restore()

    picture(c, start, p, 1600, 900, S, drawscroll)
    if t < 3.21:
        r = place(p, r0)
        if inside(r):
            atom(c, *r, t - 0.8, gate(t, 1.10, 1.48) * (1 - gate(t, 3.03, 3.2)), mat.sea)
        px, py = pin(r)
        guide_cursor(
            c,
            px,
            py,
            max(0, (t - 3.01) / 0.6),
            True,
            1.05,
            gate(t, 2.31, 2.6) * (1 - gate(t, 3.08, 3.21)),
        )
    if 7.01 < t < 10.12:
        px = x + 787 * s0
        py = y + (735 - 404 * shift) * s0
        q = gate(t, 7.08, 7.41) * (1 - gate(t, 9.44, 10.12))
        line(c, (px, y + 735 * s0), (px, py), alpha(mat.sea, 0.50 * q), 8)
        guide_cursor(c, px, py, 0, True, 1.6, q)
    if t > 9.48:
        r = place(p, (174, 644, 317, 64))
        if inside(r):
            atom(c, *r, t - 9.48, gate(t, 9.48, 10.0), mat.sea)
    mat.head(c, i, i.heading, i.keys[j], i.role, "向上滑" if j else "轻触", t, 0, fr / i.frames)
