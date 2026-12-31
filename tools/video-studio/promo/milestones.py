"""Six 2026 website milestones with two companion cards for the August migration."""

from yearbook import Note, entrances as timing

from seaside import *
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

# source stem or archive index, in point in seconds, duration.
# No sound is read from these video inserts.
footage = {
    0: (1, 21.8, 1.75),
    6: (1, 87.9, 1.58),
    7: (1, 38.6, 2.05),
    10: (1, 54.7, 1.85),
    20: (1, 120.4, 1.55),
    8: (1, 135.6, 2.62),
    3: (1, 103.75, 1.45),
    30: (0, 0.75, 1.42),
    33: (0, 3.93, 1.6),
    50: (1, 69.9, 1.8),
    51: ("trade-house", 0.05, 2.45),
    2: (2, 39.2, 2.5),
    37: (2, 22.7, 2.65),
    25: (2, 57.6, 1.7),
    41: (3, 129.6, 2.35),
    40: (0, 14.56, 1.45),
    52: (3, 455.7, 2.35),
    39: (3, 75.55, 2.4),
    4: (3, 184.13, 1.75),
    11: ("shore-west", 0, 1.76),
    54: (3, 239.1, 1.4),
    55: ("jinkela-harvest", 0.12, 1.75),
    36: ("front-two", 0, 2.02),
    56: ("darkmatter-house", 0.1, 1.92),
    14: ("niko-garden", 0, 2.34),
    13: (4, 8.05, 2.3),
    15: ("batch-drive-one", 3.5, 2.14),
    58: ("factory-wide", 2, 1.93),
    42: ("south-trace", 0.05, 1.62),
    18: ("n1860-au-cross", 0, 1.7),
    60: ("jinkela-front", 0.16, 1.77),
    61: ("front-cafe", 0, 1.95),
    62: ("n1120-sea-walk", 0, 2.16),
}
cards = {
    24: ("01.01    间歇泉 Geyser", "跨平台联机", "Java 版与基岩版同服"),
    31: ("03.31    炸服事故", "从备份恢复世界", "村民交易所在海滨重建"),
    22: ("5 月    迁入 Fabric", "机械动力加入", "基岩版账号迁往 Java 版"),
    53: ("08.07    为了更多模组", "决定降级", "1.21.11  →  1.21.1"),
    28: ("Fabric  →  NeoForge", "全存档迁移", "反向移植 49 种物品与方块"),
    26: ("08.13    核查 112 份玩家档案", "玩家数据全部保留", "背包、进度和家园都在"),
    57: ("11.26    跨平台游玩", "电脑安卓共用整合包", "手机也能玩 Java 版"),
    59: ("12.19    转用国产模型", "转向协作开发", "Zfwear · Karuha · 3猫"),
}
entrances = {
    **timing,
    24: (-0.15, 0.56),
    31: (1.31, 0.58),
    22: (2.98, 0.67),
    53: (5.71, 0.56),
    28: (6.96, 0.65),
    26: (7.99, 0.68),
    57: (10.04, 0.68),
    59: (11.96, 0.6),
    13: (10.33, 0.65),
    56: (9.02, 0.59),
    8: (0.19, 0.64),
    50: (0.36, 0.55),
    51: (1.95, 0.65),
    41: (3.32, 0.6),
}


class Clip:
    def __init__(self, i):
        name, seek, length = footage[i]
        f = Path(f"old/scene-{name:02}.mp4") if isinstance(name, int) else files[name]
        # Keep original aspect ratio and crop letterboxing or chat at the edge of older recordings.
        filters = []
        if name in [2, 3]:
            filters.append("crop=iw*0.86:ih*0.78:iw*0.1:ih*0.03")
        if name == 1:
            filters.append("crop=iw*0.895:ih*0.86:iw*0.05:ih*0.025")
        if name == 0:
            filters.append("crop=iw*0.88:ih*0.8:iw*0.06:ih*0.06")
        filters += [
            "fps=30",
            "scale=512:288:force_original_aspect_ratio=increase:flags=lanczos",
            "crop=512:288",
            "eq=saturation=1.08",
        ]
        b = sp.check_output(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-threads",
                "2",
                "-ss",
                str(seek),
                "-i",
                str(f),
                "-t",
                str(length),
                "-an",
                "-filter_threads",
                "1",
                "-vf",
                ",".join(filters),
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ]
        )
        self.frames = np.frombuffer(b, np.uint8).reshape(-1, 288, 512, 3)
        self.shape = self.frames.shape
        assert len(self) > 6, (i, f)

    def __len__(self):
        return len(self.frames)

    def __getitem__(self, i):
        return self.frames[i]


def layout(cache, panels):
    # Use V4's fixed world anchors, without loading the old cards.
    rows = [(i, *r) for i, *r in panels if i not in (21, 1, 34, 29, 44, 35)]
    rows.extend((i,) for i in range(50, 63))
    change_base = {
        4: (-205.3, 66.32, 5.43, 2.55, 77, -23),
        8: (-218.2, 67.93, 5.85, 3.12, 0, 23),
        11: (-212.63, 65.73, 1.66, 3.05, 77, 14),
        13: (-208.1, 64.57, -19.32, 2.36, 90, -23),
        14: (-214.46, 65.67, -16.55, 2.5, 90, 33),
        15: (-213.15, 65.86, -20.55, 2.1, 90, 30),
        18: (-212.18, 66.93, -30.95, 2.15, 90, 26),
        22: (-211.62, 66.68, 7.27, 2.88, 6, 16),
        24: (-223.15, 65.62, 6.51, 3.38, 0, 23),
        26: (-213.66, 65.84, -9.58, 3.29, 90, 26),
        28: (-208.33, 66.33, -5.85, 2.35, 90, 0),
        31: (-217.55, 68.16, 15.27, 3.35, 0, -22),
        36: (-209.13, 65.97, -13.92, 2.12, 90, -18),
        40: (-211.55, 66.05, 14.66, 3.05, 0, -25),
        41: (-206.0, 67.72, 14.6, 3.2, 0, -24),
        42: (-206.8, 65.43, -27.45, 2.22, 90, -28),
        50: (-223.41, 66.26, 15.03, 2.85, 0, -20),
        51: (-213.99, 65.37, 6.21, 3.1, 0, 18),
        52: (-205.6, 66.92, 8.36, 2.27, 34, 0),
        53: (-206.54, 65.38, 0.52, 1.98, 90, -22),
        54: (-207.36, 65.0, -1.36, 1.28, 90, -26),
        55: (-213.66, 64.08, -9.58, 2.68, 90, 26),
        56: (-209.13, 64.61, -13.92, 2.12, 90, -18),
        57: (-208.1, 66.0, -19.32, 2.56, 90, -23),
        58: (-213.15, 64.51, -20.55, 2.1, 90, 30),
        59: (-206.8, 66.82, -27.45, 2.36, 90, -28),
        60: (-212.09, 65.53, -31.43, 2.18, 90, 24),
        61: (-206.9, 66.47, -32.42, 2.32, 90, -24),
        62: (-206.9, 64.99, -32.42, 2.36, 90, -24),
    }
    assert set(cards).isdisjoint(footage)
    assert {i for i, *_ in rows} == set(cards) | set(footage)
    cache.clear()
    with ThreadPoolExecutor(1) as pool:
        cache.update(zip(footage, pool.map(Clip, footage)))
    cache.update({i: Note(*labels) for i, labels in cards.items()})
    return [(i, *change_base.get(i, r)) for i, *r in rows]
