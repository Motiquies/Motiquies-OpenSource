"""The classroom backup, migration and troubleshooting sequences use one actual demo copy."""


def scenes(P, lane, note):
    from takes import M
    from dataclasses import replace

    def at(n, j, z, cmd, s, act, help):
        lane((11, n, j, z), (cmd, s, act, help))

    def teach(n, j, z, *a):
        note((11, n, j, z), *a)

    def take(
        a,
        b,
        act,
        box=None,
        lens=None,
        on=0,
        off=999,
        at=0,
        name="cbackready",
        what="实拍操作",
        rate=1,
    ):
        return M(name, a, b, act, box, lens, what, on, off, at, rate)

    upt = (80, 49, 30, 33)
    home = (0, 0, 803, 465)
    folder = (177, 114, 191, 28)
    # Outline the parts of the real screen, rather than suggesting that all launchers have a common file path.
    for z, tip in enumerate(
        [
            ("游戏主菜单", "记下版本号", "先确认当前用的版本"),
            ("备份之前", "先退出游戏", "等游戏完全关闭"),
            ("PCL2 示例", "版本设置", "先认准旧实例"),
            ("PCL2 示例", "版本文件夹", "打开旧游戏的目录"),
        ]
    ):
        teach(1, 0, z, *tip)
    P[11, 1][1] = [
        take(1.74, 6.33, "回到上一级目录", upt, home, 2.2, 4.8, what="另一启动器示例"),
        take(6.33, 9.51, "只选要备份的实例", folder, home, 6.66, at=0.59),
    ]
    at(1, 1, 0, "left", 4.74, "点向上的箭头", "从实例回到上一级目录")
    at(1, 1, 1, "left", 8.22, "只点一次", "选中这个文件夹，不用打开")
    P[11, 2] = [
        [
            take(9.51, 12.13, "复制当前文件夹", folder, home),
            take(12.13, 15.84, "在左边选「文档」", (21, 172, 123, 25), home, 12.18, 14.33, 0.31),
            take(15.84, 18.55, "点空白处，让右侧接收粘贴", None, home, at=0.72),
        ],
        [
            take(18.55, 21.49, "粘贴到游戏目录外面", None, home),
            take(
                21.49,
                42.27,
                "等待文件复制完成",
                None,
                (140, 121, 667, 421),
                at=0.35,
                what="等待已加速",
            ),
        ],
    ]
    at(2, 0, 0, "Ctrl C", 10.925, "同时按下，松开", "复制原件，不要剪切")
    at(2, 0, 1, "left", 14.13, "点左栏的「文档」", "也可用自己的备份目录")
    at(2, 0, 2, "left", 17.66, "点右侧空白处", "让文件列表获得焦点")
    at(2, 1, 0, "Ctrl V", 19.628, "把副本放在这里", "原来的实例仍留在原处")
    teach(
        2,
        1,
        1,
        "等待已加速",
        "等复制结束",
        "不要提前关机或拔盘",
        "不要把副本放在原件里",
        "完成后打开副本确认",
    )

    def copy(a, b, title, rect, lens, on=0, off=999, at=0, what="核对副本"):
        return take(a, b, title, rect, lens, on, off, at, "cverifylog", what)

    P[11, 3] = [
        [
            copy(1.83, 6.58, "打开刚复制好的文件夹", folder, home, 1.98, 4.69, what="复制完成后"),
            copy(
                6.58,
                9.76,
                "检查内容，不用逐个打开",
                (179, 178, 251, 31),
                (25, 60, 607, 499),
                at=0.58,
            ),
        ],
        [
            copy(9.76, 13.42, "地图目录里可能有路标", (177, 598, 145, 32), (74, 247, 612, 421)),
            copy(
                13.42,
                18.47,
                "本地世界保存在 saves",
                (178, 493, 129, 28),
                (74, 245, 612, 425),
                at=0.41,
            ),
        ],
    ]
    at(3, 0, 0, "double", 4.655, "双击备份文件夹", "在「文档」中打开它")
    teach(
        3,
        0,
        1,
        "目录内容示例",
        "config",
        "模组设置可能存在这里",
        "常用键位也要保留",
        "记得核对 options.txt",
    )
    teach(3, 1, 0, "地图文件", "xaero", "如果有地图路标", "一并保留自己的记录", "再到新实例里核对")
    teach(
        3,
        1,
        1,
        "本地单人存档",
        "saves",
        "服务器角色另存在服端",
        "换设备或启动器",
        "请用原账号和玩家名",
    )
    # Show the selection and copy before switching to the in-game wizard.
    w = P[11, 13]
    head = w[0][0]
    check = w[1][-1]
    w[0] = [
        head,
        take(
            15.68,
            23.22,
            "看见 options.txt 的那一层",
            (178, 746, 172, 30),
            (0, 376, 704, 485),
            18.7,
            at=0.24,
            name="cupfolder",
            what="以备份目录为例",
        ),
    ]
    w[1] = [
        take(
            23.22,
            26.77,
            "单击路径右边的空白处",
            (108, 49, 906, 32),
            (23, 0, 1050, 354),
            at=0,
            name="cupfolder",
        ),
        take(
            26.77,
            29.7,
            "复制整行文件夹地址",
            (108, 49, 436, 32),
            (0, 0, 756, 433),
            at=0.355,
            name="cupfolder",
        ),
        replace(check, start=0.68),
    ]
    teach(13, 0, 0, "找到旧游戏", "版本文件夹", "仍然保留原始目录")
    teach(
        13,
        0,
        1,
        "看右侧文件列表",
        "options.txt",
        "只需确定它在这里",
        "要复制的是文件夹地址",
        "不要打开或改动文件",
    )
    at(13, 1, 0, "left", 25.09, "点地址栏的空处", "路径选中后会变蓝")
    at(13, 1, 1, "Ctrl C", 27.967, "把路径复制下来", "再回新实例的迁移界面")
    teach(13, 1, 2, "新实例", "粘贴到输入框", "电脑用 Ctrl + V", "核对来源，再点「检查」")
