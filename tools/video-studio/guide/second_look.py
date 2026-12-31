"""Explanations revealed at the second sentence while the original UI stays in view."""

from caption import *

# Short qualifiers near the actual focus. Keep the object name visible in place.
notes = {
    (2, 2): "往下滚到「关于」",
    (2, 4): "32 位请先停下",
    (3, 9): "遇到 .part 先等下载完成",
    (3, 13): "先核实文件和提示来源",
    (3, 16): "LiteralPath 后也要空格",
    (3, 18): "核对你自己的保存路径",
    (3, 19): "从第一位一直比到最后",
    (3, 23): "保留不熟悉的系统组件",
    (4, 5): "闪退先核对解压目录",
    (4, 7): "已有任务就查看进度",
    (4, 9): "网络恢复后再开原脚本",
    (4, 11): "选错可回到「版本选择」",
    (4, 12): "没找到先查下载任务",
    (4, 16): "这时不用另装原版",
    (4, 19): "进度有变化就继续等",
    (5, 2): "新旧名称要能分清",
    (5, 3): "安装后从列表选新实例",
    (5, 4): "遇到 JavaFX 提示看下一段",
    (5, 5): "也可换用 PCL2 便携版",
    (5, 7): "位置可查浏览器下载记录",
    (5, 14): "英文界面认准 Import",
    (6, 7): "新安装时列表可能是空的",
    (6, 9): "从系统菜单找到「下载」",
    (6, 10): "保持下载时的文件名",
    (6, 12): "报错先记下文件名",
    (6, 14): "只修改这一个游戏",
    (6, 15): "核对上方的实例名",
    (6, 16): "向上滑动，找完整名称",
    (6, 17): "缺少这项先检查第二个 APK",
    (6, 22): "留出系统要用的内存",
    (7, 4): "首次提示请先读完",
    (7, 7): "预设线路请点左边的按钮",
    (8, 1): "验证码用自己屏幕上的",
    (8, 2): "也可以照着原文输入",
    (8, 10): "为本服单独设一个密码",
    (8, 12): "熟悉的名字不用重新注册",
    (9, 7): "同名物品要核对模组名",
    (10, 1): "按 Esc 可退回上一页",
    (10, 3): "安卓还有轻量模式",
    (10, 6): "地图同步要单独开启",
    (10, 8): "暂停下载要另进同步设置",
    (10, 10): "开启远景另有开关",
    (10, 11): "资源吃紧可试流畅优先",
    (10, 18): "复制本次生成的指令",
    (10, 21): "先查同步状态和下载范围",
    (11, 4): "认开关上的「开」与「关」",
    (11, 8): "也可另装一份再迁移",
    (11, 10): "原 JAR 备份在 mods 外",
    (11, 12): "从这里导入旧资料",
    (11, 17): "还没核对完就保留原件",
    (12, 4): "先完全退出 PCL2",
    (12, 13): "2048M 约等于 2 GB",
    (12, 15): "反馈时附版本配置图",
    (12, 17): "应用设置后重新连接",
    (13, 4): "保留报告里的完整线索",
    (13, 7): "发给维护人员前先查隐私",
    (13, 15): "已包含客户端 spark 采样",
}


def trace_hint(frame, k, t):
    if frame.key not in notes or k != len(frame.focus) - 1:
        return None
    i = frame.item
    begin, end = frame.ticks[k : k + 2]
    if len(i.sub) < 2 or end - begin < 6:
        return None
    p = i.local[-2] / 60
    a = max(p - 0.25, begin + 3.8)
    return (notes[frame.key], t - a, end - a) if end - a > 4.0 else None


# PRECISE NOTES

import json

marks = json.loads((ROOT / "emphasis.json").read_text("utf8"))


# Points came from the true transforms of the full-resolution vector artwork.
# Illustrations are allowed to settle before the word they refer to is marked.
def writebelow(c, item, q, mode, alpha0=1):
    key, x, y, x1, y1 = item
    length = math.hypot(x1 - x, y1 - y)
    cover = gate(q, 0, 0.56)
    shrink = gate(q, 0.77, 1)
    if cover <= shrink:
        return
    c.save()
    c.translate(x, y)
    c.rotate(math.degrees(atan2(y1 - y, x1 - x)))
    offset = 15 if y < 780 else 12
    tone = 0xFF047F96
    if mode == "contrast":
        tone = 0xFFFFCD76
    elif mode == "amber":
        tone = 0xFFB46624
    elif mode == "dark":
        tone = 0xFF283E8A
    elif mode == "band":
        tone = 0xFF107B9B
    elif mode == "compare":
        tone = 0xFF4573C1
    # A fountain pen thins at the start and lifts just before it turns back.
    u = min(44, 0.22 * length)
    if mode == "band":
        a = [(-7, -12), (0.29 * length, -16, 0.66 * length, -13, length + 5, -19)]
        curve(c, a, alpha(teal, 0.12 * alpha0), 35, cover, shrink)
    if mode == "compare":
        a = [
            (-2, 6),
            (-2, offset + 3),
            (0.26 * length, offset + 5, 0.74 * length, offset, length + 2, offset + 1),
            (length + 2, 5),
        ]
    else:
        a = [
            (-0.2 * u, offset + 3),
            (0.14 * length, offset - 3, 0.58 * length, offset + 3, length + 0.16 * u, offset - 2),
        ]
    curve(c, a, alpha(tone, 0.91 * alpha0), 4 if mode != "compare" else 3.2, cover, shrink)
    if 0.018 < cover < 0.992:
        tm = sk.PathMeasure(path(a), False)
        pos = tm.getPosTan(cover * tm.getLength())[0]
        dot(c, pos.x(), pos.y(), 5.5 * math.sin(pi * cover) ** 0.5, alpha(tone, 0.98 * alpha0))
    c.restore()


def control_keys(c, u, copy):
    from studiofilm import physical_key

    # Use the empty right side while copying. After the second folder arrives the keys
    # leave the original directory uncovered by landing in the gap at the top.
    fade = gate(u, 0, 0.22) * (1 - gate(u, 0.78, 1))
    y = (421 if copy else 113) + 18 * (1 - fade)
    x = 1356 if copy else 989
    if fade > 0:
        dep = gate(u, 0.23, 0.34) * (1 - gate(u, 0.66, 0.75))
        keydep = gate(u, 0.42, 0.48) * (1 - gate(u, 0.54, 0.62))
        physical_key(c, x - 103, y, 211, 111, "Ctrl", dep, fade)
        centered(c, "+", x + 39, y + 3, 45, navy, "Medium", 42, fade)
        physical_key(
            c,
            x + 148,
            y,
            136,
            111,
            "C" if copy else "V",
            keydep,
            gate(u, 0.07, 0.26) * (1 - gate(u, 0.78, 0.98)),
        )


def action(c, i, t):
    k = (i.ch, i.index)
    records = marks.get("%d.%d" % k)
    if records is None:
        return
    for order, (a, d, targets) in enumerate(records):
        if not (a - 0.04 < t < a + d):
            continue
        u = sat((t - a) / (d - 0.05))
        if k == (11, 2):
            control_keys(c, u, order == 0)
            writebelow(c, targets[0], u, "dark")
            continue
        if k == (11, 6):
            points = [(617, 398), (706, 336, 820, 322, 968, 322), (1464, 322)]
            q = gate(u, 0.01, 0.69)
            z = gate(u, 0.11, 0.8)
            if q > z:
                curve(c, points, alpha(teal, 0.94), 6, q, z)
        if k == (13, 14):
            # A multiplayer problem may only surface once more than one player is involved.
            x = 650 + 620 * gate(u, 0.01, 0.45)
            for j in [0, 1]:
                w = gate(u, 0.08 + 0.18 * j, 0.38 + 0.18 * j) * (1 - gate(u, 0.76, 0.95))
                if w:
                    y = 543 + 88 * j
                    kx = 960 - 175 * (-1) ** j
                    w0 = gate(u, 0.14 + 0.14 * j, 0.64 + 0.14 * j)
                    p = [(709, y), (901, y - 48, 1061, y + 5, 1231, y - 16)]
                    curve(c, p, alpha(blue, 0.33 * w), 3, w)
                    pp = sk.PathMeasure(path(p), False)
                    pos = pp.getPosTan(pp.getLength() * w0)[0]
                    dot(c, pos.x(), pos.y(), 10, white, teal, 4, w)
                    dot(c, 709, y, 15, white, blue, 3, w)
        n = len(targets)
        span = 1 / (1 + 0.68 * (n - 1))
        for j, target in enumerate(targets):
            q = u / span - j * 0.68
            if not 0 < q < 1:
                continue
            word, x, y, xe, ye = target
            style = "band" if (k[1] + j) % 4 == 1 else "line"
            if k in ((8, 11), (8, 13), (13, 19), (13, 20), (13, 21), (11, 9)) and 400 <= y < 558:
                style = "contrast"
            elif word in ("新实例", "旧实例") or k in (
                (11, 11),
                (8, 15),
                (11, 3),
                (12, 2),
                (5, 1),
                (13, 12),
                (10, 19),
                (2, 7),
                (8, 5),
            ):
                style = "compare"
            elif k in ((3, 14), (6, 4), (8, 7), (12, 10), (13, 22)) and j == n - 1:
                style = "amber"
            elif (k[1] + j) % 5 == 0:
                style = "dark"
            if k == (13, 19) and j == 0:
                # Distinguish client /sparkc from the server command.
                l = measure("/spark", 50, "Medium") / measure(word, 50, "Medium")
                r = measure("/sparkc", 50, "Medium") / measure(word, 50, "Medium")
                target = (word, x + (xe - x) * l, y, x + (xe - x) * r, ye)
            writebelow(c, target, q, style)


# END INK
