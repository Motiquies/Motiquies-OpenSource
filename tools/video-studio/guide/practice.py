"""Offline training with the actual Windows capture. No OS events or installers.

All rectangles are in unscaled source pixels *after* the indicated crop.
Only the deliverable gets media. Public checkout checks work without it.
"""

import json
import subprocess
from pathlib import Path

INDEX = "01A-实拍找按钮.html"
HANDOUT = "01A-软件替换对照与练习.html"
STUDIO = Path(__file__).resolve().parent
REELS = STUDIO.parents[1]
FRAMES = {
    "notice": ("take-reel/rmxfieldnotice1.mp4", 10, (1568, 610, 350, 435)),
    "alert": ("take-reel/rmxzip360.mp4", 20, (647, 341, 624, 363)),
    "menu": ("take-reel/rmxassoc.mp4", 239.85, (120, 38, 250, 671)),
    "file": ("take-reel/rmxassoc.mp4", 248, (135, 172, 419, 90)),
    "list": ("win-safety/panel-active.png", None, (610, 381, 574, 296)),
    "wizard": ("win-safety/movie-seb-after.png", None, (603, 297, 690, 424)),
    "test": ("v2/focus/reels/runzip.mp4", 8.4, (717, 224, 474, 472)),
}


def answer(label, reason, *boxes, correct=False):
    return dict(label=label, reason=reason, boxes=boxes, correct=correct)


def case(pic, title, caption, alt, question, help_, solution, *answers):
    return dict(
        pic=pic,
        title=title,
        caption=caption,
        alt=alt,
        question=question,
        help=help_,
        solution=solution,
        answers=answers,
    )


LESSONS = [
    case(
        "notice",
        "开机建议",
        "一行是 OneDrive 更新",
        "360 提醒两个软件试图开机启动。列表里有微软 OneDrive 更新任务和好压的服务项，底部是立即禁止。",
        "只想移除好压。先找出弹窗里与它有关的那一行。",
        "先看两行名称，别只看建议和百分比。这里要认出对象，练习不会禁用服务。",
        "这页是在建议减少开机项目。先记下「好压」，关闭提示，备份压缩包和已解出的文件。自己确认不用的，再到应用列表单独卸载。不要把另一项更新任务也停了。",
        answer(
            "上面的微软更新任务", "这是 OneDrive 的更新任务。先读下面一行。", (33, 217, 255, 67)
        ),
        answer("下面的好压服务项", "这行写着「好压的服务项」。", (32, 289, 258, 66), correct=True),
        answer(
            "最下面的立即禁止",
            "这里同时列了两个启动项目。这个按钮没有说会卸载好压。",
            (115, 365, 145, 55),
        ),
        answer("右侧的忽略", "忽略只是处理提醒。题目要找的是应用名称。", (293, 217, 50, 137)),
    ),
    case(
        "alert",
        "风险警告",
        "教学机启动安装器时出现的风险告警",
        "360 进程防护提示有风险程序正在准备运行，下方有不再提醒、允许程序运行和阻止程序运行。",
        "换成这条风险告警。程序来历拿不准，哪个按钮会让这一次运行停下来？",
        "看警告正文和最下方的动词。画面里是教学机启动压缩软件时的提示。",
        "先阻止，记下弹窗来源、时间和文件名。重新核对从哪里下载、是谁启动的、为什么需要权限。别勾「不再提醒」。这条样例没有检测游戏文件，也不能据此断定某个安装包是病毒。",
        answer("不再提醒", "它影响以后的提示。你要处理的是当前这一次运行。", (225, 280, 112, 45)),
        answer("允许程序运行", "来源还不确定，先别让程序运行。", (360, 280, 96, 45)),
        answer("阻止程序运行", "你找到了阻止这次运行的选项。", (459, 280, 124, 45), correct=True),
    ),
    case(
        "menu",
        "查看属性",
        "选菜单最下方",
        "练习 ZIP 的右键菜单中同时出现了好压和 360 压缩的项目。底部还有删除、重命名和属性。",
        "练习文件的图标变了。去哪里同时看文件类型和打开方式？",
        "从菜单底部往上找。用自己知道内容的练习副本，不需要双击运行。",
        "选「属性」，看「常规」里的文件类型和打开方式。右键菜单里同时有两套解压工具，单看先后顺序猜不出默认项。Windows 11 的旧式菜单可能收在「显示更多选项」里。",
        answer(
            "用好压或 360 压缩打开",
            "这些会用指定应用处理文件。先查清它原本关联到谁。",
            (4, 29, 241, 267),
        ),
        answer(
            "打开方式",
            "这里可以临时选择程序。要同时核对类型和默认项，请找属性页。",
            (4, 321, 241, 30),
        ),
        answer(
            "删除或强力删除",
            "先别删。改了图标的 ZIP 仍可能是完整原件。",
            (4, 402, 241, 24),
            (4, 584, 241, 24),
        ),
        answer("属性", "菜单最后一项能打开这个文件的属性页。", (4, 637, 241, 29), correct=True),
    ),
    case(
        "file",
        "默认程序",
        "文件类型仍是 ZIP",
        "文件属性分两行。文件类型是好压 ZIP 压缩文件，打开方式显示 2345 好压和更改按钮。",
        "哪一处能看出，双击这个 ZIP 时会打开哪个程序？",
        "要找一项当前设置，不需要按「更改」。",
        "「打开方式」旁写着 2345 好压。上一行的 .zip 是文件后缀。文件图标变了，先检查来源和内容，不要改后缀或直接删掉重下。",
        answer("文件类型", "上面这行说的是文件类型。再向下看。", (8, 6, 400, 37)),
        answer(
            "打开方式旁的程序名", "这才是这份 ZIP 当前使用的程序。", (8, 44, 251, 42), correct=True
        ),
        answer("更改", "它能修改设置。这里只需先读旁边的名称。", (259, 44, 150, 42)),
    ),
    case(
        "list",
        "选对程序",
        "这里卸载的是 360 安全浏览器",
        "程序和功能列表里分别列着 360 安全浏览器、360 安全卫士、360 压缩、系统组件和好压。",
        "书签和资料已备份。只想卸载 360 安全浏览器，该选哪一行？",
        "先对完整名称，再对右边的发布者。不要按同一家公司批量删除。",
        "只选中「360 安全浏览器」这一行，再找「卸载」或「卸载/更改」。如果只有「更改」，先看向导是否提供移除。没有明确选项就停下查厂商说明。单位电脑请联系管理员。",
        answer(
            "360 安全浏览器",
            "你选到了浏览器。下一步还要看向导里的动词。",
            (2, 40, 567, 21),
            correct=True,
        ),
        answer(
            "360 安全卫士或 360 压缩",
            "安全防护和压缩工具与浏览器分开列出。这次先别动它们。",
            (2, 61, 567, 42),
        ),
        answer(
            "Visual C++ 运行库",
            "运行库可能被多个程序使用。不要因为名称陌生就卸载。",
            (2, 187, 567, 42),
        ),
        answer("好压", "这是另一款工具。一次只处理当前确认不用的那一项。", (2, 271, 567, 22)),
    ),
    case(
        "wizard",
        "继续卸载",
        "绿色大按钮写着",
        "浏览器向导的第二排右边是忍痛卸载，下面有绿色反馈问题按钮和一键修复链接。",
        "已确认书签副本可以打开。哪个选项会继续卸载？",
        "先找写着「卸载」的动词，再读它下面的小字。还没备份时先退出。",
        "这一版把「忍痛卸载」放在第二排右侧。其他向导可能写「仍要卸载」或「继续移除」。本次实拍到这个选择页为止。后续如果遇到清除资料、改首页或重装推荐，请先逐项看清，保留自己的资料。",
        answer(
            "反馈问题",
            "这个大按钮是反馈入口。看它上面的第二排。",
            (242, 313, 237, 61),
            (527, 375, 113, 39),
        ),
        answer("一键修复", "修复通常会保留软件。找写着卸载的那一项。", (288, 375, 148, 39)),
        answer("忍痛卸载", "你找到了继续移除的选项。", (451, 207, 187, 92), correct=True),
        answer("取消开机自启", "这只影响下次开机，不会把应用卸掉。", (44, 375, 150, 39)),
    ),
    case(
        "wizard",
        "还没备份",
        "先看清资料丢失",
        "同一张卸载页。右上角有关闭按钮。忍痛卸载下方写着卸载后将失去珍贵数据。",
        "同一个窗口，这次还没保存收藏夹。先点哪里退出？",
        "先退回去，把资料导出来，打开副本确认。",
        "先关闭向导。需要书签时，在原浏览器里打开收藏管理，导出为 HTML，放到浏览器目录外并打开检查。再核对账号能否登录，别把书签或密码发给陌生人。",
        answer("忍痛卸载", "这里明确提示数据风险。先备份再继续。", (451, 207, 187, 92)),
        answer(
            "右上角关闭", "同一张界面，准备情况会改变你的选择。", (634, 4, 42, 40), correct=True
        ),
        answer("反馈问题", "反馈并不能备份浏览器资料。", (242, 313, 237, 61)),
    ),
    case(
        "test",
        "重新检查",
        "这里系统自带的是",
        "另一台干净系统的打开方式选择框。文件资源管理器、Microsoft Store、更多应用和始终使用此应用。",
        "先在普通 ZIP 副本上试一次。选哪一项可以用 Windows 自带工具打开？",
        "这是干净系统的对照画面。第一遍不急着改默认值。",
        "先用「文件资源管理器」打开普通 ZIP 副本，试「全部解压缩」并打开文件检查。确认适用再更改默认应用。原电脑还要重启，复查应用列表、浏览器首页、文件关联和实时防护。这个对照画面不能证明前面的教学机已经卸净。",
        answer("文件资源管理器", "这是本题要找的自带工具。", (38, 128, 403, 57), correct=True),
        answer(
            "在 Microsoft Store 中查找",
            "先用已有的工具，不必为了这次检查下载软件。",
            (42, 217, 397, 60),
        ),
        answer(
            "始终使用此应用",
            "它会影响后面的 .zip 文件。先看清所选程序能否完成这次任务。",
            (46, 315, 392, 53),
        ),
    ),
]


def plan(data):
    film = next(f for f in data if f["k"] == "01A")
    result = []
    cues = [c for chapter in film["chapters"] for c in chapter["caps"]]
    for t in LESSONS:
        a = [(start, end) for start, end, cap in cues if t["caption"] in cap]
        if len(a) != 1:
            raise ValueError((t["title"], t["caption"], a))
        src, at, (_, _, w, h) = FRAMES[t["pic"]]
        assert sum(v["correct"] for v in t["answers"]) == 1
        hit = []
        for answer_ in t["answers"]:
            for x, y, dx, dy in answer_["boxes"]:
                assert 0 <= x < x + dx <= w and 0 <= y < y + dy <= h, (src, x, y)
                for X, Y, D, E in hit:
                    assert x + dx <= X or X + D <= x or y + dy <= Y or Y + E <= y, (src, x, y)
                hit.append((x, y, dx, dy))
        result.append(dict(t, w=w, h=h, frame=a[0][0], end=a[0][1]))
    return dict(video=film["file"], lessons=result)


def write(out, data, pictures=True):
    import software_school

    out.mkdir(exist_ok=True)
    software_school.handout(out / HANDOUT)
    payload = plan(data)
    if pictures:
        dest = out / "画面索引"
        dest.mkdir(exist_ok=True)
        for k, (filename, t, (x, y, w, h)) in FRAMES.items():
            src = REELS / filename
            seek = [] if t is None else ["-ss", str(t)]
            path = dest / ("01A-" + k + ".png")
            subprocess.run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-y",
                    "-threads",
                    "1",
                    *seek,
                    "-i",
                    src,
                    "-frames:v",
                    "1",
                    "-vf",
                    f"crop={w}:{h}:{x}:{y}:exact=1",
                    "-threads",
                    "1",
                    path,
                ],
                check=True,
            )
            image = path.read_bytes()
            if (
                image[:8] != b"\x89PNG\r\n\x1a\n"
                or int.from_bytes(image[16:20], "big") != w
                or int.from_bytes(image[20:24], "big") != h
            ):
                raise ValueError("Unexpected crop size for " + k)
    from wordmark import brand

    template = brand((STUDIO / "practice.html").read_text("utf8"), out)
    assert template.count("__LESSONS__") == 1
    content = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    (out / INDEX).write_text(template.replace("__LESSONS__", content), "utf8")
