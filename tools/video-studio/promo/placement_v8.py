from motion_pair import leave

"""Seaside V8. Anchors in blocks, clearance fitted to the recorded camera track."""
import numpy as np
from milestones import layout as original, entrances as old, cards as captions
from yearbook import Note
import street_windows as sw
from collections import defaultdict

cards = {
    **captions,
    53: ("08.07    为了更多模组", "决定降级", "1.21.11  →  1.21.1"),
    28: ("Fabric  →  NeoForge", "GPT 辅助全存档转换", "反向移植 49 种物品与方块"),
    26: ("08.13    核查 112 份玩家档案", "玩家数据全部保留", "背包、进度和家园都在"),
    36: ("降级与模组适配", "服主自费约 1,000 元", "开发期间的模型调用费用"),
}
entrances = {
    **old,
    31: (1.12, 0.52),
    22: (2.74, 0.61),
    53: (5.43, 0.60),
    28: (6.81, 0.62),
    26: (8.12, 0.64),
    36: (9.27, 0.6),
    56: (9.6, 0.57),
    57: (10.55, 0.62),
    59: (12.26, 0.54),
    13: (10.95, 0.66),
    42: (12.7, 0.61),
    18: (12.91, 0.64),
    60: (13.24, 0.6),
    61: (13.70, 0.59),
    62: (13.97, 0.62),
    55: (8.52, 0.60),
    4: (4.81, 0.6),
    2: (1.10, 0.60),
    25: (1.89, 0.66),
    39: (3.7, 0.57),
}
# Stagger each exit ahead of the lens passing its near edge.
exit_at = {
    24: 80,
    31: 152,
    22: 299,
    53: 421,
    28: 519,
    26: 586,
    36: 634,
    57: 720,
    59: 818,
    54: 470,
    56: 633,
    13: 719,
    42: 822,
    50: 70,
    51: 229,
    40: 252,
    4: 368,
    55: 581,
    2: 190,
    8: 167,
    25: 300,
    39: 351,
}
anchors = {
    24: (-222.94, 65.48, 6.66, 3.37, 0, 21),
    31: (-217.15, 68.05, 15.04, 3.36, 0, -21),
    22: (-211.64, 66.59, 7.32, 2.92, 6, 17),
    51: (-214.07, 64.05, 5.53, 2.85, 0, 18),
    53: (-206.34, 65.62, 0.27, 2.33, 90, -21),
    28: (-208.14, 66.69, -6.90, 3.33, 90, -6),
    26: (-213.56, 65.7, -10.85, 3.52, 90, 26),
    55: (-213.56, 63.89, -10.85, 2.69, 90, 26),
    36: (-209.20, 65.86, -15.26, 2.80, 90, -19),
    56: (-209.25, 64.37, -15.26, 2.37, 90, -19),
    57: (-208.41, 65.84, -20.00, 2.92, 90, -21),
    13: (-208.42, 64.31, -20.00, 2.53, 90, -21),
    59: (-206.70, 66.64, -28.39, 2.61, 90, -21),
    42: (-206.7, 65.12, -28.39, 2.37, 90, -21),
    18: (-212.55, 66.62, -31.31, 2.16, 90, 20),
    60: (-212.55, 65.21, -31.31, 2.17, 90, 20),
    61: (-206.94, 66.44, -33.19, 2.22, 90, -21),
    62: (-206.94, 65.02, -33.19, 2.25, 90, -21),
    8: (-218.64, 68.33, 5.48, 3.02, 0, 23),
    4: (-205.96, 65.56, 5.64, 2.39, 76, -20),
    2: (-215.44, 65.54, 5.55, 2.42, 0, 25),
    25: (-208.5, 68.8, 5.92, 2.53, 10, 19),
    54: (-206.35, 65.15, -1.86, 1.64, 90, -22),
    39: (-202.83, 68.16, 5.34, 2.9, 55, -20),
}


def layout(cache, panels):
    rows = original(cache, panels)
    cache.update({i: Note(*words) for i, words in cards.items()})
    return [(i, *anchors.get(i, r)) for i, *r in rows]


def fit():
    # Project each anchor onto a nearer parallel plane inside the open space
    # along that ray. Scale its physical width proportionately to retain parallax.
    # Keep lighting, focus and fade based on original world coordinates.
    clearance = defaultdict(list)
    for j, entries in enumerate(sw.windows[:907]):
        for p in entries:
            z, i, x0, x1, y0, y1, cx, cy, rx, rz, f, w, h, alpha, u = p
            if j >= exit_at.get(i, 908):
                continue
            r = sw.zbuf[j, y0 // 2 : (y1 + 1) // 2, x0 // 2 : (x1 + 1) // 2]
            zmax = z + abs(rz) * w * 0.5
            ratio = min(1, max(0.001, (int(r.min()) * 0.01 - 0.17) / zmax))
            clearance[i].append((j, ratio))
    # Use a smoothed lower envelope to avoid jumping over individual leaves.
    for i, values in clearance.items():
        v = np.array([r for j, r in values])
        d = np.minimum(1, np.abs(np.subtract.outer(np.arange(len(v)), np.arange(len(v)))) / 27)
        envelope = np.min(v[None, :] + d * d, axis=1)
        for j, ratio in zip((j for j, r in values), envelope):
            p = next(a for a in sw.windows[j] if a[1] == i)
            z, _, x0, x1, y0, y1, cx, cy, rx, rz, f, w, h, alpha, u = p
            a = 1 - leave(1 - (exit_at.get(i, 945) - j) / 16)
            adjusted[j, i] = (ratio, a)
    for j, entries in enumerate(sw.windows):
        out = []
        for p in entries:
            z, i, x0, x1, y0, y1, cx, cy, rx, rz, f, w, h, alpha, u = p
            if (j, i) not in adjusted:
                continue
            ratio, a = adjusted[j, i]
            if i in cards:
                ratio *= 0.91
            out.append((z, i, x0, x1, y0, y1, cx, cy, rx, rz, f, w, h, alpha * a, u, ratio))
        sw.windows[j] = out


adjusted = {}
