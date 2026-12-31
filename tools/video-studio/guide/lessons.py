"""New field lessons share the same 60 Hz edit list. Keys are stable between releases."""

from cut import Cue

NICK = (4, 22)
ALLOW = (4, 23)
MORE = (4, 24)
NAMES = {2: (4, 13), 3: (4, 13), 4: (5, 10), 5: (5, 12), 6: (6, 13), 7: (7, 3), 15: (4, 13)}


def register(items, g, films):
    # Keep the original master trace intact. The consumer cuts insert the new material
    # at the relevant step, including when the viewer opens an episode out of order.
    def lesson(key, topic, title, lines, labels, seconds):
        ch, idx = key
        assert idx == len(g[ch]), (key, len(g[ch]))
        durs = ",".join(str(round(sec * 60)) for sec in seconds)
        assert len(lines) == len(seconds)
        i = Cue("step", ch, idx, "*extension^" + durs, title, labels, lines)
        i.globalidx = len(items)
        i.start = items[-1].start + items[-1].frames
        i.topic = topic
        i.nsteps = idx
        i.lineno = 0
        items.append(i)
        g[ch].append(i)
        return key

    lesson(
        NICK,
        "账号与玩家名",
        "玩家名要用网名",
        [
            "玩家名会公开显示。给自己取个网名，别用真实姓名、生日、手机号或学号。",
            "只用英文字母、数字和下划线，建议 3 到 16 个字符。不能用中文、空格或表情。",
            "老玩家选原账号，保留原名和大小写。用微软账号登录时，核对 Java 版玩家名。",
        ],
        ["不用实名和联系方式", "例如 HarborFox_7", "旧玩家保留原名"],
        [8.1, 8.1, 8.25],
    )
    lesson(
        ALLOW,
        "网络与防火墙",
        "如果点错了怎么办",
        [
            "刚才的图是打开时的状态。家里可信的专用网络可选「专用」。在公共 Wi-Fi 上别照勾「公用」。",
            "没弹窗，或者已经点过「取消」，先连接试试。能正常进去就不用改。Windows 通常允许游戏主动连接。",
            "如果安全软件明确询问是否让这次游戏访问网络，认准启动器使用的 Java，确认来源和路径后允许联网。",
        ],
        ["看当前网络类型", "进服正常就不用重装", "第三方联网提示"],
        [9, 9.3, 9.7],
    )
    lesson(
        MORE,
        "网络与防火墙",
        "需要重新检查权限时",
        [
            "打开 Windows 安全中心，选「防火墙和网络保护」。点「允许应用通过防火墙」。",
            "需要更改时点「更改设置」。找到应用，先用「详细信息」核对路径。相同名字的 Java 也可能来自不同位置。",
            "只给需要接收入站连接的那一项勾选适用网络，点「确定」后再试。受学校或单位管理的电脑请找管理员。",
        ],
        ["从安全中心进入", "核对这一个 Java", "保存后重试"],
        [8, 9.3, 9.3],
    )
    from field_extra import expand

    expand(g)
    from labfilm import add

    add(lesson, g, films)
    from lesson_import import register as import_lesson

    global import_actions
    import_actions = import_lesson(lesson, g, films)
    for n, f in enumerate(films):
        if n in NAMES and NAMES[n] in f.path:
            f.path.insert(f.path.index(NAMES[n]), NICK)
        if n in (2, 3, 4, 5, 11, 15):
            if n == 11:
                at = f.path.index((3, 12))
                f.path[at:at] = [(4, 20), ALLOW, MORE]
            elif n in (3, 4, 5):
                at = f.path.index((5, 22))
                f.path[at:at] = [(4, 20), ALLOW]
            elif (4, 20) in f.path:
                at = f.path.index((4, 20)) + 1
                f.path[at:at] = [ALLOW]


def byfilm(i, no):
    i.film = no
    if (i.ch, i.index) == NICK and no == 5:
        i.sub[1] = "新取名只用英文字母、数字或下划线，建议 3 到 16 个字符。不能用中文、空格或表情。"
    return i
