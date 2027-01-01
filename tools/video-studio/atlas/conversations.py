"""Private, local teaching drawings. No contact data, live credential or chat export."""

from cinema import *

# Designed at 414 x 900. All names, digits and messages in the pictures are examples.
fg = 0xFF1B222D
mute = 0xFF677582
cloud = 0xFFF0F3F9
qq = 0xFF0088DF
dc = 0xFF555DE2
green = 0xFF128461
example = "MotiquiesQA"
code = "/mc bind 123456"


def clip(c, x, y, w, h, r):
    c.clipRRect(sk.RRect.MakeRectXY(R(x, y, w, h), r, r), doAntiAlias=True)


def avatar(c, x, y, r, name, hue):
    dot(c, x, y, r, hue)
    centered(c, name, x, y - 1, r * 1.04, white, "Bold", r * 1.76)


def phoneclock(c):
    tx(c, "12:39", 37, 36, 17, fg, "Bold")
    for n in range(4):
        box(c, 298 + 5 * n, 35 - 4 - 3 * n, 3.8, 4 + n * 3, 1.5, fg)
    for n in range(2):
        z = 5 + 5 * n
        curve(c, [(331 - z, 32 - z * 0.43), (331, 31 - z * 1.27, 331 + z, 32 - z * 0.43)], fg, 1.2)
    dot(c, 331, 34, 1.6, fg)
    box(c, 352, 22, 25, 14, 4, fg)
    box(c, 379, 26, 1.8, 6, 1, mute)
    centered(c, "84", 364, 29, 10, white, "Bold")


def caret(c, x, y, sz, cl=fg):
    curve(c, [(x + sz, y - sz), (x, y), (x + sz, y + sz)], cl, 2)


def typing(c, y):
    box(c, 0, y, 414, 355, 22, 0xFFDFE3E8)
    box(c, 0, y + 30, 414, 325, 0, 0xFFDFE3E8)
    for j, z in enumerate("我  你  好  嗯  可以  然后  不  现在".split()):
        centered(c, z, 21 + j * 51, y + 25, 17, fg, "Medium")
    for row, text in enumerate(("qwertyuiop", "asdfghjkl", "zxcvbnm")):
        for j, k in enumerate(text):
            x = 207 + (j - len(text) * 0.5) * 41
            box(c, x + 3, y + 55 + row * 55, 35, 45, 8, white)
            centered(c, k, x + 20.5, y + 76 + row * 55, 24, fg)
    for x, w, text in [(7, 53, "123"), (66, 47, "拼"), (119, 197, "空格"), (322, 84, "换行")]:
        box(c, x, y + 220, w, 43, 9, white)
        centered(c, text, x + w / 2, y + 241, 16, fg)


def pulse(c, x, y, t, hue=qq):
    if not 0 <= t <= 0.7:
        return
    e = herm(t / 0.7)
    dot(c, x, y, 11 + 25 * e, alpha(hue, 0.16 * (1 - e)), alpha(hue, (1 - e) * 0.85), 2)
    dot(c, x, y, 7 + 3 * sin(pi * e), alpha(white, 0.91 * (1 - e)), alpha(hue, 1 - e), 2)


def qq_row(t):
    return 401 + 96 * (1 - herm(t / 2.3))


def room_slide(t, disc):
    return herm((t - (11.66 if disc else 10.22)) / 0.49)


def input_top(t, disc, compose_at, sent_at):
    opened = gate(t - compose_at, 0.76, 1.3) * (1 - gate(t - sent_at, 0.62, 1.16))
    return (798 if disc else 758) - 290 * opened


def inbox(c, t):
    box(c, 0, 52, 414, 848, 0, 0xFFEEF4FF)
    avatar(c, 31, 87, 20, "我", qq)
    tx(c, "游戏玩家", 65, 85, 18, fg, "Bold")
    dot(c, 69, 99, 4, green)
    tx(c, "在线 · Wi-Fi", 80, 103, 12, fg)
    centered(c, "＋", 391, 85, 25, fg)
    rows = [
        ("相", "相册", "[图片]", "12:35", 0xFF817AC7),
        ("简", "我的笔记", "出发前的准备", "12:28", 0xFF43B1A1),
        ("文", "文件传输助手", "[文件]", "12:24", 0xFF2C73B4),
        ("M", "动静交映 MC 服务器", "[群公告] 进服指南", "12:05", 0xFF0B8A8C),
        ("游", "游戏讨论", "[动画表情]", "11:30", 0xFFC27961),
        ("械", "机械工坊", "周末见", "11:24", 0xFF8277D1),
        ("出", "出发小组", "已收到", "11:18", 0xFF307A8F),
    ]
    for n, (s, a, b, d, clr) in enumerate(rows):
        y = qq_row(t) + 75 * (n - 3)
        if n == 3:
            box(c, 7, y - 33, 400, 66, 13, alpha(white, gate(t, 1.6, 2.23)))
        avatar(c, 42, y, 25, s, clr)
        tx(c, a, 82, y - 4, 16, fg, "Medium", "l", 255)
        tx(c, b, 82, y + 21, 13, mute)
        tx(c, d, 395, y - 5, 12, mute, "Regular", "r")
    box(c, 0, 807, 414, 93, 0, 0xFFFAFBFF)
    for n, (z, ic) in enumerate(zip(["消息", "频道", "联系人", "动态"], ["●", "#", "人", "◯"])):
        centered(c, ic, 52 + n * 103, 833, 24, qq if not n else fg)
        centered(c, z, 52 + n * 103, 861, 12, qq if not n else fg)
    pulse(c, 203, 404, t - 9.86)


def channels(c, t):
    box(c, 0, 54, 414, 848, 0, 0xFFF3F3F6)
    box(c, 72, 65, 360, 895, 22, 0xFFFCFCFE, 0xFFE0E0E5, 0.7)
    avatar(c, 36, 94, 22, "…", 0xFF666875)
    box(c, 12, 144, 48, 48, 16, 0xFF127E86)
    centered(c, "M", 36, 168, 23, white, "Bold")
    box(c, -4, 148, 9, 40, 3, fg)
    avatar(c, 36, 228, 20, "＋", 0xFF70747B)
    tx(c, "Motiquies - 动静交映", 91, 99, 19, fg, "Bold", "l", 273)
    tx(c, "社区", 92, 119, 14, mute)
    box(c, 91, 130, 247, 34, 8, 0xFFF1F1F5)
    centered(c, "搜索", 214, 147, 15, fg, "Medium")
    centered(c, "＋", 373, 147, 20, mute)
    line(c, (92, 178), (390, 178), 0xFFE5E5E9, 1)
    c.save()
    clip(c, 73, 180, 341, 620, 0)
    for j, content in enumerate(
        (
            "成员",
            "服务器助力",
            "#   get-roles",
            "Information - 信息",
            "公告",
            "#   welcomes-and-boosts",
            "规则",
            "#   ip-and-mods",
            "Text channels - 文字频道",
            "#   general-english",
            "#   general-all-languages",
            "#   bot-calls",
            "Sync - 消息同步",
        )
    ):
        y = 225 + j * 61 - (161 * herm((t - 8.45) / 1.45))
        chosen = j == 11
        if chosen:
            box(c, 84, y - 21, 320, 43, 10, 0xFFE6E7ED)
        tx(
            c,
            content,
            94,
            y + 5,
            15.5 if j in (3, 8, 12) else 17,
            fg if chosen else mute,
            "Bold" if j in (3, 8, 11, 12) else "Medium",
            "l",
            294,
        )
    c.restore()
    box(c, 26, 808, 362, 59, 22, white, 0xFFE1E2E7, 0.9)
    avatar(c, 55, 837, 28, "我", 0xFF517AB3)
    tx(c, example, 94, 836, 17, fg, "Bold")
    tx(c, "在线", 94, 857, 13, mute)
    pulse(c, 36, 169, t - 3, dc)
    pulse(c, 191, 735, t - 11.35, dc)


def smile(c, x, y, color):
    dot(c, x, y, 10, 0, color, 1.7)
    for off in (-3, 3):
        dot(c, x + off, y - 3, 1.05, color)
    curve(c, [(x - 4, y + 2), (x, y + 7, x + 4, y + 2)], color, 1.4)


def qq_tools(c, y):
    # Portable controls. The guide typeface has no emoji or symbol fallback.
    box(c, 40, y - 10, 8, 14, 4, 0, fg, 1.6)
    curve(c, [(36, y), (36, y + 10, 52, y + 10, 52, y)], fg, 1.6)
    line(c, (44, y + 8), (44, y + 11), fg, 1.5)
    box(c, 98, y - 9, 20, 18, 4, 0, fg, 1.6)
    dot(c, 112, y - 4, 2, fg)
    curve(c, [(99, y + 5), (106, y - 2), (116, y + 7)], fg, 1.45)
    box(c, 167, y - 10, 10, 6, 3, fg)
    box(c, 161, y - 7, 22, 16, 4, 0xFFFAFAFA, fg, 1.7)
    dot(c, 172, y + 1, 4.8, 0, fg, 1.4)
    curve(
        c,
        [(226, y - 5), (246, y - 5), (244, y + 7, 236, y + 12, 228, y + 7), (226, y - 5)],
        fg,
        1.6,
    )
    for x in (232, 240):
        line(c, (x - 1, y), (x + 1, y), fg, 1.65)
    smile(c, 300, y, fg)
    dot(c, 364, y, 10, 0, fg, 1.7)
    line(c, (359, y), (369, y), fg, 1.6)
    line(c, (364, y - 5), (364, y + 5), fg, 1.6)


def compose(c, t, disc, composeAt, sentAt, manual_text=None):
    hue = dc if disc else qq
    conv = t - composeAt
    y = input_top(t, disc, composeAt, sentAt)
    entry = code if manual_text is None else manual_text
    writing = (3.75 < conv and t < sentAt) if manual_text is None else bool(entry)
    if disc:
        box(c, 0, y - 15, 414, 130, 0, white)
        box(c, 16, y, 382, 56, 19, 0xFFF0F1F5)
        centered(c, "＋", 43, y + 27, 25, mute)
        tx(c, entry if writing else "给 #bot-calls 发消息", 70, y + 33, 16, fg if writing else mute)
        smile(c, 310, y + 27, mute)
    else:
        box(c, 0, y - 9, 414, 154, 0, 0xFFFAFAFA)
        box(c, 16, y, 300 if writing else 382, 42, 10, white, 0xFFBACAD7, 0.9)
        if writing:
            tx(c, entry, 29, y + 28, 17, fg)
            if manual_text is not None:
                box(c,30+measure(entry,17),y+10,1.4,22,.65,qq)
        qq_tools(c, y + 68)
    if writing:
        box(
            c,
            322 if not disc else 337,
            y + (0 if not disc else 8),
            74 if not disc else 55,
            42,
            11,
            hue,
        )
        centered(
            c, "发送", 359 if not disc else 364, y + (21 if not disc else 29), 16, white, "Medium"
        )
    if y < (798 if disc else 758):
        if int(t * 2) % 2 == 0 and not writing:
            box(c, (66 if disc else 29), y + 10, 2, 23, 1, qq)
        typing(c, y + (67 if disc else 94))
    pulse(c, 103, y + 20, conv - 0.59, hue)
    if manual_text is None and 2.08 < conv < 3.75:
        box(c, 36, y - 65, 121, 47, 12, fg)
        centered(c, "粘贴", 96, y - 42, 17, white)
        pulse(c, 95, y - 43, conv - 3.31, hue)
    pulse(c, 364, y + 22, t - sentAt + 0.38, hue)
    return y


def room(c, t, disc, err=False, manual_text=None):
    hue = dc if disc else qq
    time = t if disc else t + 0.5
    entered = 100 if err else (23.96 if disc else 24.55)
    sent = t - entered if not err else 26
    expires = err and t < 15.50
    surfacebg = 0xFFFBFBFD if disc else 0xFFF0F0F0
    box(c, 0, 51, 414, 848, 0, surfacebg)
    caret(c, 17, 88, 9)
    tx(c, "# bot-calls" if disc else "动静交映 MC 服务器", 52 if disc else 42, 92, 18, fg, "Bold")
    if disc:
        dot(c, 59, 106, 4, green)
        tx(c, "4 人在线", 72, 110, 11, mute)
        dot(c, 379, 90, 8, 0, fg, 1.8)
        line(c, (386, 97), (393, 104), fg, 2)
    else:
        for j in range(3):
            line(c, (380, 82 + j * 6), (397, 82 + j * 6), fg, 1.55)
    line(c, (0, 120), (414, 120), 0xFFD2D4DA, 0.3)
    y = 294 - 56 * gate(sent, 1.44, 1.86)
    if disc:
        tx(c, "#", 21, 209, 27, fg, "Bold")
        tx(c, "bot-calls", 60, 209, 23, fg, "Bold")
    else:
        centered(c, "12:39", 207, 209, 12, mute)
    if sent >= 0:
        r = out(sent / 0.47)
        s = 18 * (1 - r)
        if disc:
            avatar(c, 38, y + s - 4, 21, "我", 0xFF387AB0)
            tx(c, example, 70, y + s - 5, 16, dc, "Bold")
            tx(c, "今天 12:39", 198, y + s - 5, 12, mute)
            tx(c, code, 70, y + s + 22, 17, fg)
        else:
            avatar(c, 381, y + s, 21, "我", 0xFF357FB0)
            tx(c, "我", 351, y + s - 7, 13, mute, "Medium", "r")
            box(c, 158, y + s + 4, 194, 50, 12, 0xFFC6EAFF)
            centered(c, code, 255, y + s + 27, 18, fg)
    if sent > 1.72:
        b = gate(sent, 1.72, 2.10)
        y += 127 + (1 - b) * 22
        avatar(c, 35, y, 21, "M", 0xFF108B9E)
        tx(c, "Lumino Glaze" if disc else "服务器助手", 68, y - 8, 16, fg, "Bold")
        box(c, 183 if disc else 167, y - 24, 42, 19, 5, hue)
        centered(c, "APP" if disc else "机器人", 204 if disc else 188, y - 15, 11, white)
        if not disc:
            box(c, 64, y + 4, 328, 85, 12, white)
        if disc:
            box(c, 68, y, 136, 23, 6, 0xFFE4E7FF)
        tx(c, "@" + example, 72, y + 19, 15, hue, "Medium")
        if expires:
            tx(c, "验证码不存在或已过期。", 72, y + 47, 16, fg)
            tx(c, "请先尝试登录服务器获取验证码。", 72, y + 72, 16, fg)
        else:
            tx(c, "绑定成功：" + example, 72, y + 47, 17, fg, "Medium")
        box(
            c,
            65,
            y + (1 if disc else 5) - 6,
            327,
            94 if expires else 74,
            12,
            0,
            alpha(mat.orange if expires else green, b),
            1.6,
        )
    compose(c, t, disc, (15.45 if disc else 15.12) if not err else -40, entered if not err else -35, manual_text)


def picture(t, disc, err):
    b, s, c = surface(828, 1800)
    c.scale(2, 2)
    c.clear(0xFFF6F7FB if disc else 0xFFEFF3FF)
    z = 1 if err else room_slide(t, disc)
    if z < 1:
        (channels if disc else inbox)(c, t)
    if z > 0:
        c.save()
        c.translate(414 * (1 - z), 0)
        room(c, t, disc, err)
        c.restore()
    phoneclock(c)
    box(c, 142, 880, 130, 5, 3, fg)
    return s.makeImageSnapshot()


# The detail pane and the handset use exactly the same source image in each frame.
def lens(t, disc, err):
    if err:
        return (
            (15, 321, 389),
            ("验证码过期", "先查两处空格与频道", "绑定成功", "用原来的玩家名重新加入")[
                min(3, bisect_right([7.5, 15.5, 23], t))
            ],
            (
                "重新连接服务器，取最新的一条。",
                "别人发过的数字不能用。",
                "先核对机器人回复的玩家名。",
                "手机后台退出了，就重开原实例。",
            )[bisect_right([7.5, 15.5, 23], t)],
        )
    start = 15.45 if disc else 15.12
    sent = 23.96 if disc else 24.55
    opening = room_slide(t, disc)
    delta = t - start
    sy = input_top(t, disc, start, sent)
    # Keep the full long-press menu and the input in the lens together.
    menu = gate(delta, 1.36, 1.97) * (1 - gate(delta, 3.76, 4.18))
    input_y = sy - 36 - 34 * menu
    after = t - sent
    message_y = 251 - 56 * gate(after, 1.44, 1.86)
    rows = (
        [
            (gate(t, 6.26, 6.93), 675, "向上滑动频道列表", "在「文字频道」里找 #bot-calls。"),
            (opening, 49, "核对顶部频道名", "只在 #bot-calls 发送绑定指令。"),
        ]
        if disc
        else [
            (
                gate(t, 6.78, 7.22),
                qq_row(t) - 65,
                "点开 QQ 正式群",
                "门户群、私聊都不接收这条指令。",
            ),
            (opening, 49, "核对顶部群名", "先办好入群手续，再在正式群操作。"),
        ]
    )
    rows.extend(
        [
            (gate(delta, -0.88, -0.39), input_y, "点下方输入框", "切到聊天软件后再粘贴。"),
            (
                gate(delta, 0.72, 1.28),
                input_y,
                "长按输入框，点「粘贴」",
                "跨设备时，照着游戏输入自己的指令。",
            ),
            (
                gate(delta, 3.76, 4.15),
                input_y,
                "核对指令和两处空格",
                "123456 仅作示例，换成你的验证码。",
            ),
            (
                gate(after, -1.62, -1.22),
                input_y,
                "点右侧「发送」",
                "群里只发绑定指令，别发游戏密码。",
            ),
            (
                gate(after, 0.01, 0.30),
                message_y,
                "等机器人回复",
                "只看与你刚发出的指令对应的回复。",
            ),
            (
                gate(after, 1.78, 2.17),
                328,
                "核对「绑定成功」后的名字",
                "玩家名正确，就回游戏用原账号重连。",
            ),
        ]
    )
    y, big, note = (
        (68, "打开 Motiquies 服务器", "认准「动静交映」的服务器名。")
        if disc
        else (qq_row(t) - 65, "从「消息」进入群聊", "QQ 和 Discord 任选其一。")
    )
    # A wipe between two live areas, never a long pan through blank messages.
    # A room slides in from the right at this same fractional screen boundary.
    for q, other, title, body in rows:
        if q <= 0:
            break
        if q < 1 and other != y:
            return (y, other, q), *((title, body) if q >= 0.5 else (big, note))
        if q >= 0.5:
            y, big, note = other, title, body
    return (y, y, 0), big, note


def lens_strips(t, disc, err):
    rect, big, note = lens(t, disc, err)
    if err:
        x, y, w = rect
        return [(x, y, w, 0.45 * w, 0.0, 1.0)], big, note
    before, after, progress = rect
    split = 1 - progress
    h = 414 * 334 / 1060
    strips = [
        (0, row, 414, h, left, right)
        for row, left, right in ((before, 0, split), (after, split, 1))
        if right > left
    ]
    return strips, big, note


import choreography as _motion


def exchange(pl, c, fr):
    i = pl.i
    t = fr / 60
    err = i.index == 7
    disc = i.index != 5
    mat.bed(c, i.ch, t)
    hue = mat.accents[i.ch] if not disc else 0xFF4859AD
    img = picture(t, disc, err)
    strips, big, note = lens_strips(t, disc, err)
    _motion.group(c, _motion.arrive(t, 0, 0.43), y=19)
    mat.card(c, 165, 131, 358, 726, 46, 0xFF20354B)
    px, py, fp = 184, 145, 0.774
    c.save()
    clip(c, px, py, 414 * fp, 900 * fp, 33)
    pic(c, img, px, py, 414 * fp, 900 * fp)
    c.restore()
    for x, y, w, h, left, right in strips:
        c.save()
        c.clipRect(R(px + (x + left * w) * fp - 2, py, (right - left) * w * fp + 4, 900 * fp))
        box(c, px + x * fp, py + y * fp, w * fp, h * fp, 8, 0, hue, 3)
        c.restore()
    # Switch the leader at the midpoint, when its opacity reaches zero.
    x, y, w, h, _, _ = max(strips, key=lambda item: item[5] - item[4])
    for dy, yy in ((0, 277), (h, 606)):
        fy = py + (y + dy) * fp
        visibility = 1.0 if len(strips) == 1 else herm(abs(2 * strips[-1][4] - 1))
        curve(
            c,
            [(px + (x + w) * fp + 3, fy), (547, fy, 572, yy, 636, yy)],
            alpha(hue, 0.6 * visibility),
            2.6,
            _motion.arrive(t, 0.16, 0.39),
        )
    c.restore()
    _motion.group(c, _motion.arrive(t, 0.045, 0.47), x=21, y=10)
    mat.card(c, 605, 159, 1173, 665, 34, white)
    tag = "结果核对" if err else ("Discord" if disc else "QQ 群聊")
    box(c, 660, 198, 199, 56, 18, hue)
    centered(c, tag, 759, 225, 29, white, "Bold", 175)
    _motion.words(
        c,
        tx,
        t,
        "操作示意   /   虚构昵称和验证码",
        899,
        236,
        30,
        mat.slate,
        "Medium",
        wait=0.15,
        lift=6,
    )
    lx, ly, lw, lh = 661, 276, 1060, 334
    c.save()
    clip(c, lx, ly, lw, lh, 16)
    if err:
        lx += 142
        lw = 775
    for x, y, w, h, left, right in strips:
        c.save()
        # Non-overlapping clips, no blended copies of any line of text.
        c.clipRect(R(lx + left * lw, ly, (right - left) * lw, lh))
        pic(c, img, lx, ly, lw, lh, 1, (2 * x, 2 * y, 2 * w, 2 * h))
        c.restore()
    c.restore()
    box(c, 661, 276, 1060, 334, 16, 0, 0xFFDCE6EF, 1)
    _motion.words(c, tx, t, big, 660, 697, 53, hue, "Bold", "l", 1030, wait=0.14)
    _motion.words(c, tx, t, note, 662, 764, 38, mat.deep, "Medium", "l", 1049, wait=0.22)
    c.restore()
    mat.head(c, i, i.heading, "", i.role, "手机操作示意", t, 0, fr / i.frames)


def explain(pl, c, fr):
    from controls import keys

    i = pl.i
    t = fr / 60
    j, age, span = where(i, fr)
    k = i.index
    theme = mat.accents[8]
    mat.bed(c, 8, t)
    if k == 4:
        code = "Ctrl + V" if j else "Alt + Tab"
        ev = (
            [("Ctrl", 1.45, 3.23), ("V", 1.96, 2.50), ("Enter", 5.58, 6.4)]
            if j
            else [("Alt", 1.12, 3.9), ("Tab", 2.11, 2.66)]
        )
        labels = (
            ("先按住 Ctrl", "再轻按 V", "核对内容后按回车")
            if j
            else ("先按住 Alt", "轻按 Tab，找到聊天软件", "看清窗口后松开 Alt")
        )
        focus = 1.74 if j else 1.91
        msg = labels[0 if age < focus else 1 if age < (4.02 if j else 3.44) else 2]
        _motion.group(c, _motion.arrive(t, 0, 0.45), y=14)
        mat.card(c, 67, 148, 1786, 633, 35, white)
        keys(c, 672, 476, 1064, ev, age, ("Ctrl", "V", "Enter") if j else ("Alt", "Tab"))
        when = 4.02 if j else 3.44
        since = age - (when if age >= when else focus if age >= focus else 0)
        _motion.words(c, tx, age, code, 1284, 388, 69, theme, "Bold", "l", 501, wait=0.03)
        _motion.words(
            c, tx, since, msg, 1284, 482, 44, mat.deep, "Medium", "l", 510, length=0.21, lift=5
        )
        tx(
            c,
            "QQ 正式群或 #bot-calls" if j else "切换到聊天软件",
            1284,
            563,
            35,
            mat.slate,
            "Medium",
            "l",
            484,
            _motion.arrive(age, 0.11, 0.36),
        )
        c.restore()
        mat.head(c, i, i.heading, "", i.role, "键盘演示", t, 0, fr / i.frames)
        return
    reg = k == 11
    bind = k == 3
    cmd = (
        ("/mc", "bind", "123456")
        if bind
        else ("/register", "你的密码", "重复密码")
        if reg
        else ("/login", "你的密码")
    )
    tags = (
        ("英文斜杠", "小写字母", "示例数字")
        if bind
        else ("注册命令", "新密码", "再输一遍")
        if reg
        else ("登录命令", "原来的密码")
    )
    field = (
        "原绑定指令   /   只发到 QQ 正式群或 Discord 的 #bot-calls"
        if bind
        else "游戏聊天栏   /   密码只在游戏里输入"
    )
    warning = (
        "请用自己屏幕上的六位数字" if bind else "两次密码必须一致" if reg else "密码只输入一次"
    )
    tip = (
        "两处各空一格，行尾不加标点。"
        if bind
        else "图里的文字是占位提示，不要原样输入。"
        if reg
        else "看到「欢迎回来」再登录，先检查斜杠。"
    )
    _motion.group(c, _motion.arrive(t, 0, 0.45), y=24)
    mat.card(c, 102, 163, 1716, 623, 32, white)
    _motion.words(c, tx, t, field, 172, 251, 39, theme, "Medium", "l", 1530, wait=0.07, lift=8)
    mat.rule(c, 173, 289, 1566, 0xFFD9E5EF, gate(t, 0.02, 0.46), 3)
    xs = [416, 960, 1504] if len(cmd) > 2 else [615, 1305]
    unit = i.durs[0] / (60 * len(cmd))
    for n, (a, loc, tag) in enumerate(zip(cmd, xs, tags)):
        q = _motion.arrive(t, n * unit, 0.46)
        y = 427 + 12 * (1 - q)
        selected = j == 0 and n == min(len(cmd) - 1, int(t / unit))
        co = theme if selected or j == 1 and n == len(cmd) - 1 else mat.deep
        box(c, loc - 209, y - 90, 418, 132, 22, alpha(mat.pair(co, white, 0.935), q))
        centered(c, a, loc, y - 27, 61, co, "Bold", 399, q)
        centered(c, tag, loc, y + 93, 34, mat.slate, "Medium", 458, q)
        if n:
            sep = gate(t, n * unit - 0.54, n * unit + 0.02)
            mid = (xs[n - 1] + loc) / 2
            curve(
                c,
                [(mid - 30, 397), (mid - 30, 415), (mid + 30, 415), (mid + 30, 397)],
                alpha(mat.orange, sep),
                5,
            )
            centered(c, "空格", mid, 449, 25, mat.orange, "Bold", 110, sep)
    tx(c, warning, 177, 654, 48, mat.deep, "Bold", "l", 1436, gate(t, 0.39, 0.93))
    tx(c, tip, 177, 725, 35, mat.slate, "Medium", "l", 1490, gate(t, 0.73, 1.25))
    c.restore()
    mat.head(c, i, i.heading, "", i.role, "指令格式", t, 0, fr / i.frames)
