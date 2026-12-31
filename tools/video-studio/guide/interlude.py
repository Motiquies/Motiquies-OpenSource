"""Lessons inserted at the actual action, including when viewed out of order.
No simulated OS surfaces. Keep the captured frame and its coordinates together."""

from sequences import A, P, M, pg, annotated, where
from lessons import NICK, ALLOW, MORE


def names(pl):
    n = pl.i.film
    if n == 4:
        v = P("hmplayhome", "左上角是账号", (561, 372, 193, 51), (515, 310, 636, 378))
    elif n == 5:
        v = pg("05-12", (21, 126, 582, 27), (0, 0, 626, 344))
    elif n == 6:
        v = pg("06-07", (1272, 305, 163, 172), (997, 157, 603, 475))
    elif n == 7:
        v = M("player", 19.5, 19.53, "本集使用演示账号", (543, 527, 267, 38), (512, 343, 499, 400))
    else:
        v = M("player", 5.39, 5.62, "游戏用户名", (542, 528, 270, 42), (506, 300, 528, 437))
    return [
        A(
            v,
            "在游戏和聊天里都能看到",
            "请用网名",
            "不用真实姓名或学校",
            "不含手机号、生日、学号",
            "也不要把密码填在这里",
            tag="保护隐私",
        ),
        A(
            v,
            "取名示例 · 请自己另取",
            "HarborFox_7",
            "只用 A–Z  a–z  0–9  和  _",
            "建议 3 到 16 个字符",
            "不能用中文、空格、表情",
            tag="填写规范",
        ),
        A(
            v,
            "已经玩过或绑定过",
            "用原玩家名",
            "大小写和下划线照旧",
            "微软账号看 Java 版名字",
            "安装的实例可以另起名",
            tag="重装也一样",
        ),
    ]


def network(k):
    name = pg("04-20", (136, 191, 436, 99), (27, 107, 579, 245))
    btn = pg("04-20", (385, 474, 123, 30), (269, 410, 381, 112))
    check = pg("04-20", (38, 305, 337, 48), (16, 246, 553, 220))
    if k == (4, 20):
        return [
            A(
                name,
                "Windows 防火墙提示",
                "先确认程序",
                "本例是游戏用的 OpenJDK",
                "核对 Java 文件的位置",
                "图中是初始状态，尚未选择",
                tag="初始画面",
            ),
            A(
                btn,
                "可信的家庭专用网络",
                "允许访问",
                "先取消「公用网络」",
                "只勾选「专用网络」",
                "再点击框出的按钮",
                tag="核对后操作",
            ),
        ]
    if k == ALLOW:
        return [
            A(
                check,
                "看自己的网络环境",
                "只选需要的",
                "这里是改动前的窗口",
                "不要照抄初始勾选",
                "公共 Wi-Fi 别全选",
                tag="初始画面",
            ),
            A(
                pg("07-06", (121, 423, 932, 239), (55, 344, 1150, 413)),
                "没有弹窗或已点取消",
                "先试着连接",
                "只进服务器通常不需要",
                "手动开放入站端口",
                "能进游戏就不用再改",
                tag="先尝试",
            ),
            A(
                name,
                "另有软件询问联网权限",
                "只允许本次游戏",
                "看名称和程序所在文件夹",
                "确认是游戏使用的 Java",
                "威胁告警要另行处理",
                tag="核对路径",
            ),
        ]
    return [
        A(
            name,
            "重新检查权限时",
            "Windows 安全中心",
            "找「防火墙和网络保护」",
            "点「允许应用通过防火墙」",
            "先核对要检查的应用",
            tag="操作路径",
        ),
        A(
            name,
            "有多个同名应用时",
            "看详细信息",
            "点「更改设置」",
            "找到游戏所用的 Java",
            "核对路径，别一次勾好几个",
            tag="操作路径",
        ),
        A(
            btn,
            "修改后再试一次",
            "保存设置",
            "适用网络按需勾选",
            "点「确定」，回到游戏",
            "单位电脑先问管理员",
            tag="操作路径",
        ),
    ]


def extra(pl, c, fr):
    if pl.k == NICK:
        notes = names(pl)
    elif pl.k in ((4, 20), ALLOW, MORE):
        notes = network(pl.k)
    else:
        from labfilm import special

        return special(pl, c, fr)
    return annotated(pl, c, fr, notes)
