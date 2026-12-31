"""Screen evidence is original, silent VMware footage. Labels belong beside it."""

from dataclasses import replace
from takes import M, P
from pathlib import Path


def lab(name, a, b, r=None, l=None, s=1):
    return replace(M(name, a, b, "", r, l, v=s), name=f"../../take-reel/r{name}.mp4")


def still(name, r=None, l=None):
    return P("../../win-safety/" + name + ".png", "", r, l)


def row(v, seconds, caption, key, main, *details, kind="教学机实录"):
    assert 4.5 <= seconds <= 25 and 1 <= len(details) <= 4
    assert len(caption) < 92, caption
    return v, seconds, caption, key, main, details, kind


def gather(which):
    from labclasses import repair, portable

    return [repair, portable][which - 14]()


notes = {}


def add(lesson, g, films):
    for num, ch, title, headline, nxt, step, summary, color, view in [
        (
            14,
            3,
            "电脑总弹窗怎么办",
            "先备份和卸载，再选替代工具",
            2,
            "收拾好电脑，再安装游戏",
            "卸载不用的软件，重启复查。需要时再装替代工具，用原来的文件检查。",
            3,
            "coast-39",
        ),
        (
            15,
            4,
            "保留 360 安装",
            "只用 PCL2 便携版，认清每种提示",
            7,
            "到了主菜单，再去绑定",
            "本集保留 360 安全卫士与安全浏览器。安全拦截和普通推广要分开看。",
            4,
            "coast-40",
        ),
    ]:
        assert len(films) == num
        path = []
        topics = []
        for heading, chapter in gather(num):
            topics.append((ch, len(g[ch]), heading))
            for label, seq in chapter:
                key = (ch, len(g[ch]))
                lesson(
                    key,
                    heading,
                    label,
                    [x[2] for x in seq],
                    [x[3] for x in seq],
                    [x[1] for x in seq],
                )
                notes[key] = seq
                path.append(key)
        if num == 15:
            path += [(4, j) for j in (7, 8, 11, 12, *range(13, 22))]
        films.append(type(films[0])(title, headline, path, topics, nxt, step, summary, color, view))


def special(pl, c, fr):
    from sequences import A, annotated

    return annotated(pl, c, fr, [A(s[0], s[3], s[4], *s[5], tag=s[6]) for s in notes[pl.k]])
