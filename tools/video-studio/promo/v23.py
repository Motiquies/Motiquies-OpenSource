from glass23 import glass
from portrait_fx import wave, rise, soft, mark, confetti
from film_paths import *
from math import sin, cos, pi
from bisect import bisect_right
import io, random, sys

intro = """0|你的存档/怎么办|1.21.11  →  1.21.1
0.5|你的存档/怎么办|动静交映   2026 年 8 月
1.16|你的存档/怎么办|要带走整个世界
1.99|要重开吗|换版本还要换模组加载器
2.62|背包呢|
3.09|房子呢|
3.68|交易所呢|
4.395|带上旧世界|
5.01|保留玩家数据|每个背包都跟着走
5.67|2026.08.07|决定回迁
6.535|为更多玩法|回到模组支持更丰富的版本
7.28|1.21.11|原服使用 Fabric
8.025|1.21.1|目标版本使用 NeoForge
8.47|反向移植|把新版物品和生物带回 1.21.1
8.915|补写兼容层|让旧版模组读懂原来的库存
9.51|GPT 辅助开发|编写批量转换工具
10.04|全存档降级|区块　实体　玩家档案
10.595|自费约 1000 元|服主出资　IdadWind 提供主机
11.035|先在副本演练|保留原档  验证失败就回滚"""
from tech20 import panel

table = """08.13 源档扫描|扫描源档 112名玩家 逐类清点 73,117个实体|8 月 13 日只统计源档这一个副本|flow:区域文件/区块数据/实体记录
村民身份|查村民档案 1,216名村民 比对UUID 无重复身份|这一批新增的村民还需深入比对|code:当时待复核/23 名村民
交易所|读取交易表 查买入物品 查卖出物品 927条配方|交易配方来自源档   下方物品为示例|pair:示例输入/小麦/示例输出/绿宝石
玩家属性|读取旧属性 映射新字段 转换211,551条 修正7项属性|新格式要求区分玩家和通用属性|code:属性前缀/minecraft:player.*
新版物品与方块|旧版读不出 逐个查ID 找到50种 移植49种|下界合金马铠先用占位物保留原始数据|pair:反向移植/49 种/占位保存/1 种
背包里的物品|读取背包 查组件别名 匹配新字段 转换2,278条|遇到未知 ID 时保留物品数据|pair:基础信息/物品 ID/附加信息/组件
旧配方书|查旧配方 限定41个ID 锁定62条 复查须归零|名单外的异常会阻止继续迁移|pair:首轮/限定名单/二次启动/异常即停
试炼刷怪笼|读配置报错 结构不兼容 转换8,705份 修复崩溃|配置读取器期望收到键值结构|code:原报错/Not a map
新版生物兼容|鹦鹉螺护甲 重启不掉甲 快乐恶魂 存档能读取|护甲还做了替换和清空测试|pair:装备读写/已验证/多人骑乘/当时待测
机械动力列车|朝向误读为下 列车转弯崩溃 读取north 写回NORTH|源档里有 4 节车厢使用小写朝向|flow:初始朝向/组装方向/向南兜底
机械动力溜槽|客户端卸载 回调仍触发 溜槽已移除 跳过旧回调|在 onAdded 入口查当前位置|pair:仍是溜槽/继续加载/方块已变/取消回调
药水流体|药水换单位 原值810 换算成8mB 仅限两条|两条样本之外仍按严格规则换算|pair:已核准样本/允许舍入/其他余数/中止转换
稻草人库存|读取旧库存 槽位编号越界 兼容旧格式 避免读档崩溃|手持物与护甲原本存在两张列表里|code:新库存结构/ItemStackHandler
空砧板也会崩溃|全服查砧板 9块都为空 6块缺标签 3块空标签|同时检查切割进度和产物栏|pair:切割次数/全部为零/产物栏/全部为空
CC 电脑|冷启动超时 停服也超时 延长启动等待 延长停服等待|普通 Lua 脚本的时限保持不变|pair:启动等待/30 → 120 秒/停服等待/1 → 30 秒
旧主世界|扫描旧世界 标记已建区 保护原地形 保住原建筑|旧区块禁止重新生成|code:源档扫描/927,157 个区块
地形交界|查生成边界 21,018条边 检查衔接 预防断层|没有混合标记的区块可能出现断层|code:缺少混合标记/18,120 个区块
08.15 高度图兼容|读取旧数组 逐列查范围 检查填充位 异常交回原版|只转换填充位全部为零的旧数组|clip:height
每张高度图|每区块256列 解开9位数据 换成10位 重新打包|64 位整数用量从 37 个增至 43 个|pair:旧布局/每组 7 列/新布局/每组 6 列
保护区隔离测试|划出保护区 选定区块 更新地形 同步兴趣点|保护范围跨越 40 个区域文件|code:保护半径/1,536 格
启动后复核|启动测试服 重新读档 逐块比对 地形全吻合|参考档也经过一次启动和保存|code:保护区样本/29,305 个区块
保护区外|核查区外 核对1,764条 比对旧记录 区外零改动|同期区内高度图的差异也为零|flow:原始字节/时间戳/逐项比对
实体迁移演练|核对198个 保留安全位置 排查碰撞 标记待复核项|保留原位的实体也参与碰撞检测|bar:原地,126/碰撞,51/复核,21
安全落点筛选|水生要有水 陆生要落脚 飞行要净空 72个换位置|距离相同时优先选水平位移小的点|bar:同区块,61/跨区块,11
掉落物|65个掉落物 逐件读取 对照原档 65件全一致|物品种类相同也要核对全部附加数据|code:读取复合标签/Item
实体数据复核|只改坐标 UUID无增减 编号无重复 其余数据一致|坐标以外的字段按类型计算哈希|flow:排除 Pos/计算哈希/比对清单
写入与回滚演练|写前比原档 有变动就停 写后再核验 演练回滚|写入失败时自动恢复原文件|code:故障注入与数据测试/13 项通过
画框缓存|找回原图 补回缩略图 迁移174张 画框重现|原图与缩略图各 87 张   缓存列入白名单|clip:paint
JourneyMap 转 Xaero|读取白天地图 写531份区域包 重跑转换 两轮校验一致|每个区域包都记录源文件校验值|clip:map
三个维度的路标|主世界45个 下界2个 末地3个 50个全保留|路标名称中的冒号需要单独转义|code:每条路标/14 个字段
正式回迁|社区协助测试 停服存盘 再核对原档 确认后写回|截至 3.1.0 的历史开发用量估算|code:开发 Token/11,215.5M"""
rows = [r.split("|") for r in table.splitlines()]
beats = [(word, n, h, "", k) for h, line, n, keys in rows for k, word in enumerate(line.split())]
assert len(rows) == 31 and all(len(r[1].split()) == 4 for r in rows)
rapid = beats[:64]
middle = beats[64:] + [
    ("世界降级了", "1.21.11 → 1.21.1", "动静交映", "", 0),
    ("存档没重置", "玩家数据完整保留", "动静交映", "", 1),
]
outro = """50.04|版本/可以回退|1.21.11   →   1.21.1
52.44|属于你的/时间不能|每一次上线都算数
54.50|海滨的路|还通向你家|1120-sea-walk
55.885|你上次/离开的地方||front-two
59.19|就是这次/旅程的起点||front-two
61.59|不说再见|Never Say Goodbye
63.235|下次/上线见|NEVER SAY GOODBYE
65.64|Motiquies|motiquies.yuchan.moe"""


def parse(block):
    return [(row.split("|") + ["", ""])[:4] for row in block.splitlines()]


start = len(parse(intro))
offset = start + 64 - 30
events = (
    parse(intro)
    + [
        [str(11.62 + j * 0.3), word, note, ""]
        for j, (word, note, heading, _, _) in enumerate(rapid)
    ]
    + [
        [str(30.82 + j * 0.3), word, note, ""]
        for j, (word, note, heading, _, _) in enumerate(middle)
    ]
    + parse(outro)
)
assert len(middle) == 62
# Frame-accurate text editing cues at 60 fps. The final marker is exclusive.
times = [
    0,
    30,
    70,
    119,
    157,
    185,
    222,
    263,
    299,
    340,
    393,
    438,
    482,
    507,
    534,
    570,
    603,
    635,
    662,
    696,
    714,
    732,
    750,
    768,
    786,
    804,
    822,
    840,
    858,
    876,
    894,
    912,
    930,
    948,
    966,
    984,
    1002,
    1020,
    1038,
    1056,
    1074,
    1092,
    1110,
    1128,
    1146,
    1164,
    1182,
    1200,
    1218,
    1236,
    1254,
    1272,
    1290,
    1307,
    1327,
    1343,
    1362,
    1379,
    1397,
    1416,
    1433,
    1451,
    1469,
    1487,
    1505,
    1524,
    1543,
    1560,
    1578,
    1596,
    1614,
    1632,
    1650,
    1668,
    1686,
    1704,
    1722,
    1740,
    1758,
    1776,
    1794,
    1811,
    1831,
    1847,
    1866,
    1884,
    1902,
    1920,
    1938,
    1956,
    1974,
    1992,
    2010,
    2028,
    2046,
    2064,
    2082,
    2100,
    2118,
    2136,
    2154,
    2172,
    2190,
    2208,
    2226,
    2244,
    2262,
    2280,
    2298,
    2316,
    2334,
    2352,
    2370,
    2388,
    2406,
    2424,
    2442,
    2460,
    2478,
    2496,
    2514,
    2532,
    2550,
    2568,
    2586,
    2604,
    2622,
    2640,
    2658,
    2676,
    2694,
    2712,
    2730,
    2748,
    2766,
    2784,
    2801,
    2820,
    2838,
    2856,
    2873,
    2892,
    2910,
    2928,
    2946,
    3003,
    3146,
    3270,
    3354,
    3551,
    3695,
    3794,
    3939,
    4152,
]
assert len(events) + 1 == len(times)
assert min(np.diff(times)) >= 15, min(np.diff(times))
navy = "#262a41"
paper = "#f7f5fc"
colors = ["#9fd9e6", "#a6c2ef", "#e8c1f0", "#f0a7a2", "#f5bd88", "#fdd67d", "#b6ca96"]
dark = ["#536085", navy]


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(typeface), size)


def label(draw, text, y, size, ink):
    size = min(size, int(91800 / max(font(100).getlength(text), 1)))
    ft = font(size)
    l, t, r, b = draw.textbbox((0, 0), text, font=ft)
    draw.text((540 - (r + l) / 2, y - (t + b) / 2), text, font=ft, fill=ink)


clips = {n: Path(f"cards/slot-{n:02}.mp4") for n in (4, 6, 41)}
# Source rectangles are measured on 180 x 120 contact sheets.
animations = {
    start + 108: (6, 0, 2.5, (5, 30, 177, 80)),
    start + 68: (4, 0.35, 2.35, (7, 28, 170, 110)),
    start + 112: (41, 0.25, 2.3, (59, 26, 121, 86)),
}


@lru_cache(10)
def motion(index):
    number, begin, length, rect = animations[index]
    frames = times[index + 4] - times[index] + 14
    w = 332 if number == 41 else 686
    h = round(w * 2 * (rect[3] - rect[1]) / (3 * (rect[2] - rect[0])))
    left, top, right, bottom = rect
    vf = f"crop=iw*{right - left}/180:ih*{bottom - top}/120:iw*{left}/180:ih*{top}/120,scale={w}:{h},fps={frames / length}"
    raw = sp.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-threads",
            "2",
            "-filter_threads",
            "1",
            "-ss",
            str(begin),
            "-i",
            str(clips[number]),
            "-vf",
            vf,
            "-frames:v",
            str(frames),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def compose(index, f):
    im = scene(index)
    j = index - start
    if 0 <= j < 124:
        group = j // 4
        first = start + group * 4
        t = (f - times[first]) / (times[first + 4] - times[first])
        im = im.copy()
        im.alpha_composite(panel(rows[group], t, font), (76, 1090 + rise(t)))
    index = start + 4 * ((index - start) // 4)
    if index not in animations:
        return im
    frames = motion(index)
    # Follow the time the mask actually exposes the lower illustration.
    u = max(0, min(1, (f - times[index] + 2) / (times[index + 4] - times[index] - 1)))
    data = frames[round((0.62 * u + 0.38 * soft(u)) * (len(frames) - 1))]
    patch = Image.fromarray(data)
    distance = np.max(249 - data.astype("int16"), axis=2)
    alpha = Image.fromarray(np.uint8(np.clip((distance - 7) * 8, 0, 255)))
    im = im.copy()
    im.paste(patch, (540 - patch.width // 2, 1430 - patch.height // 2 + rise(t)), alpha)
    return im


def background(i):
    if i == 0:
        return dark[0]
    if i < start:
        return [navy, paper][i % 2]
    if i == len(events) - 1:
        return paper
    if i >= start + 126:
        return dark[(i - offset + int(i >= start + 131)) % 2]
    return colors[(i - start) % 7]


@lru_cache(5)
def scene(i):
    _, text, note, art = events[i]
    color = background(i)
    ink = paper if color in dark + [navy] else navy
    im = Image.new("RGBA", (1080, 1920))
    if text == "Motiquies":
        return im

    d = ImageDraw.Draw(im)
    if 13 <= i < 19:
        label(d, text, 923, 183, ink)
        label(d, note, 1135, 57, ink)
        return im
    if i < 9:
        label(d, "动静交映   Motiquies", 255, 54, ink)
        label(d, "MC 服务器降级了", 491, 106, ink)
        if i < 3:
            label(d, "你的存档", 850, 213, ink)
            label(d, "怎么办", 1090, 213, ink)
            label(d, note, 1410, 70, ink)
            return im

    if start <= i < start + 126:
        j = i - start
        _, _, heading, detail, k = (rapid + middle)[j]

        label(d, heading, 486, 76, ink)
        label(d, text, 791, 211, ink)
        if j >= 124:
            label(d, note, 1150, 60, ink)
        if detail and k >= 1:
            label(d, detail, 1300, 49, ink)
        return im
    lines = text.split("/")
    size = min(320, int(90800 / max(font(100).getlength(s) for s in lines)))
    for k, part in enumerate(lines):
        label(d, part, 933 + (k - (len(lines) - 1) / 2) * size * 1.07, size, ink)
    if note.strip():
        label(d, note, 933 + size * len(lines) * 0.535 + 94, 50, ink)
    return im


tail_changes = {
    95 + offset: [(3436, "还记得吗"), (3497, "家还在")],
    96 + offset: [(3650, "接着玩吧")],
}


def render(f):
    i = bisect_right(times, f) - 1
    if i + 1 < len(events) and times[i + 1] - f <= 7:
        i += 1
    delta = f - times[i]
    if i and delta < 7:
        previous = compose(i - 1, f)
        if i - 1 in tail_changes:
            previous = previous.copy()
            old = ImageDraw.Draw(previous)
            old.rectangle((0, 705, 1080, 1170), fill=(0, 0, 0, 0))
            label(old, tail_changes[i - 1][-1][1], 933, 188, paper)
        im = Image.composite(compose(i, f), previous, wave(delta))
    else:
        im = compose(i, f).copy()
    for index, seq in tail_changes.items():
        if index != i or delta < 8:
            continue
        for frame, title in seq:
            if f < frame - 7:
                break
            replacement = scene(index).copy()
            d = ImageDraw.Draw(replacement)
            d.rectangle((0, 705, 1080, 1170), fill=(0, 0, 0, 0))
            label(d, title, 933, 188, paper)
            if f < frame + 7:
                im = Image.composite(replacement, im, wave(f - frame))
                break
            if f < times[i + 1] - 7:
                im = replacement
            else:
                im = Image.composite(scene(i + 1), replacement, wave(f - times[i + 1]))
    phase = delta
    mask = wave(delta) if i and delta < 7 else None
    prevcol = background(max(i - 1, 0))
    currentcol = background(i)
    if i in tail_changes and delta >= 7:
        for ft, _ in tail_changes[i]:
            if f < ft - 7:
                break
            prevcol = currentcol
            currentcol = dark[1 - dark.index(currentcol)]
            phase = f - ft
            mask = wave(f - ft) if f < ft + 7 else None
    if i - 1 in tail_changes and delta < 7 and len(tail_changes[i - 1]) % 2:
        prevcol = dark[1 - dark.index(prevcol)]
    im = glass(f, prevcol, currentcol, mask, im, phase)
    if i == len(events) - 1 and delta >= 0:
        logo = mark(min(93, delta))
        im.paste(logo, (80, 802), logo)
        if delta >= 72:
            opacity = soft((delta - 72) / 15)
            ink = tuple(round(a + (b - a) * opacity) for a, b in zip((255, 253, 245), (25, 39, 67)))
            label(ImageDraw.Draw(im), events[i][2], 1140, 60, ink)
    confetti(im, f, i, times, colors)
    return im


if __name__ != "__main__":
    pass
elif "audit" in sys.argv:
    print("visual cuts", len(times) - 2, "frames", times[-1])
elif "preview" in sys.argv:
    sheet = Image.new("RGB", (1080, 1152))
    for k, i in enumerate([12, 13, 14, 15, 16, 17, 18, 19, 35, 38, 39, 87, 127, 131, 140]):
        t = (times[i] + 8) / 60
        sheet.paste(render(round(t * 60)).resize((216, 384)), (k % 5 * 216, k // 5 * 384))
    sheet.save("preview23.jpg", quality=94)
else:
    out = sp.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1080x1920",
            "-r",
            "60",
            "-i",
            "-",
            "-an",
            "-threads",
            "2",
            "-filter_threads",
            "1",
            "-vf",
            "noise=c0s=5:c0f=u",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "Never-Say-Goodbye-V23.mp4",
        ],
        stdin=sp.PIPE,
    )
    for frame in range(4152):
        if frame % 300 == 0:
            print(frame, flush=True)
        out.stdin.write(render(frame).tobytes())
    out.stdin.close()
    raise SystemExit(out.wait())
