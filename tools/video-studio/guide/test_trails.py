"""Check routes and source clocks without loading any private recordings."""
import os
import re

os.environ.setdefault("MQ_PLAN_ONLY", "1")
from trail_plan import FILMS, G, section

EXPECTED = "00 01 02 03 04 06 07 08 09 10 10A 10B 10C 11 11A 11B 12 12A 12B 12C 13 13A 01A 02B".split()
NEEDED = {
    "07": ("QQ", "Discord", "bot-calls", "玩家名"),
    "08": ("按 V", "F1"),
    "10": ("自动更新", "过渡版", "备份"),
    "10A": ("重试", "日志"),
    "10B": ("检查", "导入"),
    "10C": ("删除",),
    "11B": ("网络",),
    "12C": ("直接输入地址",),
}


def check():
    if not __debug__:
        raise RuntimeError("Run without -O")
    assert set(FILMS) == set(EXPECTED)
    assert FILMS["00"].length == 4428
    for key in EXPECTED:
        f = FILMS[key]
        pos = f.totalintro
        pieces = []
        assert f.links and all(k in FILMS and k != key and title for k, title in f.links)
        assert len(f.intimes) == len(f.path)
        ticks = [t for t, label in f.points]
        assert ticks == sorted(set(ticks)) and 0 <= ticks[0] < f.length and ticks[-1] < f.length
        for pair in f.path:
            source = G[pair[0]][pair[1]]
            item = section(f, source)
            assert item.frames == source.frames > 0 and f.intimes[pair] == pos
            pos += item.frames
            pieces.extend([item.heading, *item.sub])
        if key != "00":
            assert pos == f.finish and f.length == pos + f.ends
        text = "\n".join(pieces)
        assert not re.search(r"Prism|\bF9\b", text, re.I), key
        for word in NEEDED.get(key, ()):
            assert word in text, (key, word)
    print(len(FILMS), "routes,", sum(f.length for f in FILMS.values()), "frames")


if __name__ == "__main__":
    check()
