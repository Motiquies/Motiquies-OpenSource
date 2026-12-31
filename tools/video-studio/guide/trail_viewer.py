"""Build a local, audience-first viewer for the 24-part edition.

Run beside trail_plan.py after the visual and sound masters are muxed. No
distributed assets are needed for --check. Each episode can be read off disk
without a server, and a text/chapters edition is generated from the same cues.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote

import package_film
import practice
import quiet
import trail_credits
import trail_map
import trail_plan
import wordmark
from care import marked

ORDER = ("00 01 02 03 04 06 07 08 09 10 10A 10B 10C 11 11A 11B 12 12A 12B 12C 13 13A 01A 02B").split()
PRIMARY = [
    [
        "电脑新手",
        ["01", "02", "07", "08", "09"],
        "熟悉电脑可以从 02 开始。安装方式选一种，看到游戏主菜单后看 07。",
    ],
    [
        "安卓新手",
        ["06", "07", "08", "09"],
        "用 Zalith 2 导入标准 ZIP。看到主菜单，接着看 07，在手机上绑定和登录。",
    ],
    [
        "老玩家",
        ["10", "10A", "10B", "10C"],
        "先让原实例自动更新。能进服且资料齐全就完成了。换实例看 10B，确认好用后再清理。",
    ],
]
SIDE = [
    ["已有启动器", ["03", "04"]],
    ["更新、迁移与清理", ["10", "10A", "10B", "10C"]],
    ["弹窗和文件拦截", ["01A", "02B", "11", "11A", "11B"]],
    ["下载、安装与进服", ["12", "12A", "12B", "12C"]],
    ["卡顿和求助", ["13A", "13"]],
]
ALIASES = {
    "00": "总索引 选集 路线 入门",
    "01": "解压鼠标右键双击扩展名电脑配置系统版本磁盘空间",
    "02": "电脑 下载客户端 便携包 新手 PCL2 玩家名 网名",
    "03": "PCL2标准包 已装启动器",
    "04": "HMCL标准包 已装启动器",
    "06": "安卓 手机安装 ZL2 Zalith 渲染器 APK",
    "07": "群聊 进群 加群 QQ Discord bot-calls 绑定 验证码 密码 注册 登录 线路",
    "08": "语音聊天 聊天键 查配方 移动 画框 翻译 F1 F7",
    "09": "视频设置 远景 DH 地图同步 钠 FPS 性能 轻量模式 光影",
    "10": "游戏版本 自动更新 一直显示旧版本 升级进度 重启次数 过渡版",
    "10A": "更新失败 升级回退 保护 重新尝试自动更新 重试",
    "10B": "重装 存档丢失 导入旧资料 按键地图收藏恢复 换电脑 换手机 数据迁移",
    "10C": "备份 空间不足 磁盘满了 删除重复文件 清理副本",
    "11": "误报报毒 未知发布者 被删 风险提示 文件消失 隔离 拦截",
    "11A": "哈希校验 SHA256 损坏 下错文件 文件不完整",
    "11B": "无法联网 防火墙 允许访问 网络权限",
    "12": "浏览器下载失败 国内网络 中国线路 卡住 ZIP打不开 无法解压 速度慢",
    "12A": "启动器安装失败 缺模组 缺Java 下载卡住 重复起名 重新填写版本名",
    "12B": "安卓崩溃 闪退 手机黑屏 安卓黑屏 渲染器 花屏 内存不够",
    "12C": "进不了服 超时 连接失败 直接连接 直接输入地址 断线 版本不匹配",
    "13": "求助反馈 日志 崩溃报告 闪退日志 手机日志 报错",
    "13A": "走路掉帧 转头卡顿 低帧 网络延迟 性能测试",
    "01A": "开机广告 360 2345 全家桶 弹窗推广 卸载工具 浏览器主页被改 藏起来的卸载按钮",
    "02B": "保留360安全卫士 安装便携版",
}
STUDIO = Path(__file__).resolve().parent


def clock(frame):
    minute, second = divmod(frame // 60, 60)
    return f"{minute:02}:{second:02}"


def dataset():
    trail_map.install()
    assert set(ORDER) == set(trail_plan.FILMS) == set(ALIASES)
    assert {k for _, r, _ in PRIMARY for k in r} | {k for _, r in SIDE for k in r} | {"00"} == set(ORDER)
    rows = []
    for key in ORDER:
        f = trail_plan.select(key)
        _, _, index = package_film.cards(f)
        assert f.key == key
        assert index[0]["t"] == 0 and index[-1]["e"] == f.length
        last = -1
        for chapter in index:
            assert chapter["t"] >= last and chapter["t"] < chapter["e"] <= f.length
            last = chapter["e"]
            chapter["notices"] = []
            for a, b, cap in chapter["caps"]:
                assert chapter["t"] <= a < b <= chapter["e"], (key, chapter["title"], a, b)
                notice = marked(cap)
                chapter["notices"].append(notice.kind if notice else "")
        if any(n not in ORDER for n, _ in f.links):
            raise ValueError("Unresolved episode link " + key)
        rows.append(
            {
                "k": key,
                "title": f.title,
                "lead": f.lead,
                "duration": clock(f.length),
                "frames": f.length,
                "chapters": index,
                "advice": f.premise,
                "links": f.links,
                "file": quote("分集/" + f.file.name),
                "sub": quote("分集字幕/" + f.sub.name),
                "search": ALIASES[key],
            }
        )
    practice.plan(rows)
    return rows


def metadata(rows):
    text = {"episodes": rows, "routes": PRIMARY, "side": SIDE}
    return json.dumps(text, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def validate_cues(row, path):
    text = path.read_text(encoding="utf-8-sig").strip()

    def frame(stamp):
        h, m, s, ms = map(int, re.split("[:,]", stamp))
        return round(60 * (3600 * h + 60 * m + s + ms / 1000))

    actual = []
    for block in re.split(r"\n\s*\n", text):
        _, timing, *words = block.splitlines()
        a, b = timing.split(" --> ")
        actual.append((frame(a), frame(b), "".join(words)))
    expected = [(a, b, s) for c in row["chapters"] for a, b, s in c["caps"]]

    def compact(s):
        return "".join(s.split())

    if len(actual) != len(expected):
        raise ValueError(f"Subtitle count differs in {row['k']}")
    for i, ((a, b, s), (x, y, want)) in enumerate(zip(actual, expected), 1):
        if a != x or b != y or compact(s) != compact(want):
            raise ValueError(f"Subtitle differs in {row['k']} at cue {i}")


def poster(out, video, key):
    directory = out / "画面索引"
    directory.mkdir(exist_ok=True)
    path = directory / ("预览-" + key + ".webp")
    if path.is_symlink() or path.resolve() != path:
        raise ValueError("Unexpected poster link")
    if not path.is_file() or path.stat().st_mtime < video.stat().st_mtime:
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-y",
                "-ss",
                "21" if key == "00" else "5.8",
                "-threads",
                "1",
                "-i",
                str(video),
                "-frames:v",
                "1",
                "-filter_threads",
                "1",
                "-vf",
                "scale=1440:-2:flags=lanczos",
                "-c:v",
                "libwebp",
                "-q:v",
                "88",
                "-threads",
                "1",
                str(path),
            ],
            check=True,
        )
    return quote("画面索引/" + path.name)


def build(out, preview=False, exercise=True, credits=None):
    from urllib.parse import unquote

    rows = dataset()
    trail_credits.attach(rows, trail_credits.read_sheet(credits))
    out = out.resolve()
    contents = []
    guide = []
    for row in rows:
        video = out / unquote(row["file"])
        sub = out / unquote(row["sub"])
        row["ready"] = video.is_file() and video.stat().st_size > 0 and sub.is_file()
        if row["ready"]:
            validate_cues(row, sub)
            row["photo"] = poster(out, video, row["k"])
        elif not preview:
            raise FileNotFoundError(video)
        tag = row["k"] + " · " + row["title"] + "   " + row["duration"]
        contents.append(tag)
        guide.append(tag)
        for c in row["chapters"]:
            line = clock(c["t"]) + "  " + c["title"]
            contents.append("  " + line)
            guide.extend(("", line))
            guide.extend(clock(a) + "  " + s for a, _, s in c["caps"])
        contents.append("")
        guide.extend(("", ""))
    source = (STUDIO / "trail_offline.html").read_text("utf8")
    if source.count("__TRAILS__") != 1:
        raise ValueError("Missing or repeated data slot")
    out.mkdir(exist_ok=True, parents=True)
    page = wordmark.brand(source, out).replace("__TRAILS__", metadata(rows))
    for name, value in (
        ("Start.html", page),
        ("chapters.txt", "\n".join(contents)),
        ("text-guide.txt", "\n".join(guide)),
    ):
        (out / name).write_text(value, encoding="utf8")
    if credits:
        lines = ["海滨启程 · 分集配乐", "时间为每首曲子在本集的开始位置。\n"]
        for r in rows:
            lines.append(r["k"] + " · " + r["title"])
            for song in r["tracks"]:
                lines.append(f"  {clock(song['t'])}  {song['title']}  /  {song['artist']}")
            lines.append("")
        (out / "tracks.txt").write_text("\n".join(lines), encoding="utf-8-sig")
    if exercise:
        practice.write(out, rows, pictures=True)
    print(
        sum(r["ready"] for r in rows),
        "available.",
        len(rows),
        "episodes.",
        sum(len(r["chapters"]) for r in rows),
        "chapters.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument(
        "--preview", action="store_true", help="Allow missing media and mark it unavailable."
    )
    parser.add_argument("--check", action="store_true", help="Validate navigation without recordings.")
    parser.add_argument("--credits", type=Path, help="Optional reviewed on-screen credit sheet")
    args = parser.parse_args()
    if args.check:
        data = dataset()
        trail_credits.attach(data, trail_credits.read_sheet(args.credits))
        assert all("Prism" not in json.dumps(x, ensure_ascii=False) for x in data)
        print(
            len(data),
            "episodes and",
            sum(len(c["caps"]) for r in data for c in r["chapters"]),
            "cues checked",
        )
    elif args.folder is None:
        parser.error("provide the output directory containing both media and subtitles")
    else:
        build(args.folder, args.preview, credits=args.credits)
