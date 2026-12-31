"""Assemble the private player package from an explicit list. Never collect arbitrary files."""

from player_bundle import *
from collections import Counter
from datetime import datetime
from subprocess import check_output
import re, shutil

archive = OUT.parent / "Motiquies-3.5.0-入门指南-16集.zip"
notes = OUT / "先看这里.txt"
toc = OUT / "chapters.txt"
credits = OUT / "配乐与谱源.md"
hashes = OUT / "SHA256SUMS.txt"
textguide = OUT / "text-guide.txt"
credit = {
    "sax": "Rhoda G · Love is like a flame",
    "arc": "Josh Leake · Arc",
    "light": "Snigellin · When I see the light at that Time",
    "star": "黒魔 · Will Be A Small Star",
    "forest": "ARForest · where am I",
    "snow": "黒魔 · First Snow",
    "space": "HOYO-MiX · 太空漫步 Space Walk",
    "riz": "louxilou · Rizline 菜单背景音乐",
    "welcome-aac": "中华航空机上安全须知 · 用户提供的无人声 AAC",
}


def stamp(seconds):
    m, s = divmod(round(seconds * 1000), 60000)
    return f"{m:02d}:{s / 1000:06.3f}"


def readme():
    notes.write_text(
        """海滨启程　｜　动静交映 Motiquies 3.5.0 入门指南

先把下载的教程 ZIP 完整解压。
在解压后的文件夹里双击 Start.html。用 Edge 或 Chrome 打开即可，不用安装插件。
播放和搜索都能离线使用。选择在线帮助或练习页内的外部资料时才会打开对应网站。

看哪一集

00　不到两分钟，先看看从哪里开始。
01　第一次用电脑。练鼠标、认键盘、看电脑配置、找文件和解压。
01A　弹窗太多、浏览器或 ZIP 打开方式变了。先备份文件和收藏，逐个卸载多余工具，重启后再按需安装。
02　第一次在 Windows 上装游戏。用 PCL2 便携版，完整解压再启动。
02B　打算保留 360，想看 PCL2 安装时可能遇到的提示。
03、04、05　已有 PCL2、HMCL、Prism。按自己的启动器选一集，导入标准 ZIP。
06　安卓手机。安装 Zalith Launcher 2 和渲染器，再导入标准 ZIP。
07　游戏安装完毕。选线路，在 QQ 正式群或 Discord 的 #bot-calls 频道完成绑定。
08　第一次进世界。移动、查配方、聊天、看画框翻译和退出。
09　看画面与性能设置，按需开启地图同步和远景。
10　老玩家更新与数据导入。已经重装也别删旧实例，先在新实例里打开「选项」中的数据迁移功能，核对来源后预览。
11　下载文件、校验、安全提示和防火墙。
12　下载慢、打不开、黑屏、闪退，按现象排查。
13　找到日志，录制卡顿，检查隐私后再反馈。

怎么边看边操作

• 点「本集章节」选一步。看不清可以全屏，操作来不及可以暂停、退 10 秒或调到 0.75 倍。
• 01A 的「软件替换对照与练习」可单独打开，按用途选工具，练习判断 6 种提示。
• 搜索框能查全部分集。可以输入「QQ 绑定」「拒绝访问」「火绒」「重装后找回设置」「升级失败」「ZIP 打不开」「安卓黑屏」「闪退日志」。
• 「连续播放」默认关闭。选择路线后再打开，可跟随路线观看。已有启动器时，03、04、05 任选一集就会接到 07。
• 播放进度尽量保存在当前浏览器本地。移动文件夹、更换浏览器或隐私模式可能使记录失效。
• 想用系统播放器，直接打开「分集」里的 MP4。章节标记需要播放器支持。每集已内嵌中文字幕，外置 SRT 供编辑时使用。
• 手机文件管理器可能不允许本地网页访问同一文件夹。遇到黑屏请直接打开「分集」里的对应 MP4。
• 「chapters.txt」有总目录和时间点，「text-guide.txt」是可查找的文字版。每集从头计时。

提示

教学用的是 3.5.0 实例、Windows 10 教学机和安卓模拟环境。只有明确标注为实录的内容用于说明实测结果。
01A 演示到卸载选项。后面用另一套干净环境核对结果。02B 的防护提示与后面的正常安装来自不同录制。
QQ 和 Discord 的画面用演示资料重制。用自己的游戏名和当次指令，别用片中示例。不要向群聊发密码或登录令牌。
官网帮助　https://motiquies.yuchan.moe/server-help.html
""",
        "utf-8-sig",
        newline="\r\n",
    )


def metadata():
    rows = [
        "# 海滨启程 · 配乐剪辑表",
        "",
        "本地审片用。按用户给出的录音署名填写，不附独立音乐文件。对外发布前请另行核对音乐和素材的使用许可。",
        "",
        "正片无旁白。第 00 集从欢迎音乐开始，只用转调前的部分。其余集使用用户提供的八首成曲，保留点击、按键、纸张、笔刷和转场音效。不含此前的原创配乐或基于 ZF 采样的二次编曲。",
        "",
        "时间均为分、秒、毫秒。成片的交叠区间是换曲衔接。原曲时间按源文件起点计算，末端含衰减和尾音。",
        "",
        "| 集 | 曲目 | 成片位置 | 选取原曲区间 |",
        "| --- | --- | --- | --- |",
    ]
    used = set()
    logs = []
    for f in ORDER:
        a = json.loads(Path("proof/verify-" + f.key + ".json").read_text("utf8"))
        assert (
            f.file.stat().st_size == a["bytes"]
            and sha(f.file) == a["sha256"]
            and sha(f.sub) == a["subsha"]
        )
        logs.append(a)
        for k, p, q, x in a["sourceAudio"]:
            assert k in credit and k in ({"welcome-aac"} if f.no == 0 else set(songs))
            y = x + q - p
            if f.no == 0:
                assert y < 158
            used.add(k)
            rows.append(
                f"| {f.key} | {credit[k]} | {stamp(p)} – {stamp(q)} | {stamp(x)} – {stamp(y)} |"
            )
    assert used == set(credit)
    credits.write_text("\n".join(rows) + "\n", "utf8")
    return logs


def collect():
    source = [
        OUT / "01A-软件替换对照与练习.html",
        notes,
        OUT / "Start.html",
        toc,
        textguide,
        credits,
    ]
    for f in ORDER:
        source.extend(
            [f.file, f.sub, IMAGES / (f.key + "-full.webp"), IMAGES / (f.key + "-mini.webp")]
        )
    assert all(
        p.is_file() and not p.is_symlink() and OUT.resolve() in p.resolve().parents for p in source
    )
    assert len({s.name for s in source}) == len(source)
    assert all("\n" not in p.name and p.stat().st_size for p in source)
    hashes.write_text(
        "".join(sha(p) + "  " + p.relative_to(OUT).as_posix() + "\n" for p in source), "utf8"
    )
    return source + [hashes]


def check_all():
    decoded = json.loads(Path("proof/decoded.json").read_text("utf8"))
    assert [(i, n) for i, n, b in decoded] == [(f.key, f.length) for f in ORDER]
    assert not any(b for i, n, b in decoded), [x for x in decoded if x[2]]
    r = json.loads(Path("proof/play/report.json").read_text("utf8"))
    assert (
        len(r["playback"]) == 16
        and not r["problems"]
        and not r["messages"]
        and len(r["checks"]) >= 64
    )
    expected = []
    count = 0
    for f in ORDER:
        ch = json.loads(Path("proof/verify-" + f.key + ".json").read_text("utf8"))["chapters"]
        count += ch
        expected.append([f.key, ch, f.length, count])
    assert count == 351 and r["playback"] == expected, (r["playback"], expected)


def build():
    check_all()
    readme()
    logs = metadata()
    files = collect()
    tmp = archive.with_suffix(".zip.part")
    folder = "Motiquies 入门指南 3.5.0"
    with zipfile.ZipFile(tmp, "w", allowZip64=True) as z:
        for p in files:
            z.write(
                p,
                folder + "/" + p.relative_to(OUT).as_posix(),
                compress_type=zipfile.ZIP_STORED
                if p.suffix in {".mp4", ".webp"}
                else zipfile.ZIP_DEFLATED,
            )
    with zipfile.ZipFile(tmp) as z:
        assert len(z.infolist()) == len(files)
        for p in files:
            with z.open(folder + "/" + p.relative_to(OUT).as_posix()) as s:
                assert hashlib.file_digest(s, "sha256").hexdigest() == sha(p), p
        assert z.testzip() is None
    os.replace(tmp, archive)
    digest = sha(archive)
    archive.with_name(archive.name + ".sha256").write_text(f"{digest}  {archive.name}\n", "utf8")
    print("archive", archive.name, len(files), archive.stat().st_size, digest)
    proof = dict(
        files=len(files),
        bytes=archive.stat().st_size,
        digest=digest,
        films=len(logs),
        frames=sum(i["frames"] for i in logs),
        chapters=sum(i["chapters"] for i in logs),
        subtitles=sum(i["subtitles"] for i in logs),
        verified=True,
    )
    Path("proof/delivery-summary.json").write_text(json.dumps(proof, indent=2), "utf8")


if __name__ == "__main__":
    if "dry" in sys.argv:
        readme()
        metadata()
        print("Files listed", len(collect()))
    else:
        build()
