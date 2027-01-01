"""Build the local Motiquies route player. No imports from the render pipeline.

The default uses a private review directory. To publish the
finished HTML next to an assembled library, explicitly pass --output. The page
never needs an HTTP server. Only the MP4s and optional SRT links stay external.
"""
from __future__ import annotations

import argparse
import base64
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("RET", HERE.parents[2]))
# Mirror atlas_stage.out() without importing the render queue and its dependencies.
DELIVERY = Path(os.environ.get("ROUTE", Path(os.environ.get("DEL", "review")).parent / "入门指南-路线卡片版"))
PREVIEW = ROOT / "return-review" / "offline" / "Start.html"
PREVIOUS = Path(os.environ.get("PREV", DELIVERY.parent / "入门指南-跟做版"))
LOGOS = {
    "Motiquies.png": "0e248666d7b31529671c88348d5aa88cd0b7ce383a471c17bb82ecda92186dbc",
    "Motiquies-motion.png": "088f15c7df19f63b238cea12650a32bf6de91f6d353242a0f99362ec00177f73",
}
GROUPS = [
    ("开始之前", "实在不知道从哪看，可以先看 00。", "00 01"),
    ("电脑安装", "第一次用选 02。已有启动器选 03 或 04。保留 360 的演示另见 02B。", "02 03 04 02B"),
    ("安卓安装", "手机用 Zalith Launcher 2 导入标准 ZIP。", "06"),
    ("第一次进服和游戏操作", "熟悉 MC、第一次来本服，直接看 07。", "07 08 09"),
    ("老玩家", "先看 10。已能正常进服、资料也齐全，就不用往下做了。", "10 10A 10B 10C"),
    ("电脑工具与弹窗", "01A 可以从头连看。其他各集按需要单独选学。", "01A 01B 01C 01D"),
    ("下载和安装出错", "按卡住的位置选。遇到拦截提示先保留原文。", "11 11A 11B 12 12A 12B"),
    ("连接、卡顿与求助", "选最像你遇到的情况。", "12C 13A 13"),
]
EXPECTED = frozenset(k for _, _, keys in GROUPS for k in keys.split())
ROUTES = [
    ("pc", "电脑新手", "从基础到安装", "01 02 07 08 09"),
    ("mobile", "安卓新手", "手机导入标准包", "06 07 08 09"),
    ("return", "老玩家", "原实例自动更新", "10 10A 10B 10C"),
]
TAGS = {
    "00": "总索引 选集 路线 先看哪集 怎么开始 入门",
    "01": "电脑操作 解压 鼠标 右键 双击 扩展名 后缀名 电脑配置 系统版本 磁盘空间 内存 自动分配 便携版和标准版",
    "01A": "开机广告 360 2345 全家桶 弹窗推广 捆绑 卸载工具 浏览器主页被改 解压软件 好压 默认应用 多装了软件",
    "01B": "换安全软件 防护 杀毒软件 Windows安全中心 Defender 提供程序 360安全卫士",
    "01C": "办公软件 播放器 VLC LibreOffice Writer 常用工具 视频播放",
    "01D": "SoftCnKiller Softsn Killer adwView 弹窗定位 拖动准星 广告弹窗 窗口来源 网站通知 扫描结果 安全清理 风险",
    "02": "电脑下载客户端 PCL2便携版 网名 离线登录 正版",
    "02B": "保留360安全卫士 安装便携版 360浏览器",
    "03": "已有PCL2 导入标准包",
    "04": "已有HMCL 导入标准包",
    "06": "安卓安装 手机安装 ZL2 Zalith 渲染器 APK",
    "07": "绑定 进群 加群 QQ Discord bot-calls 琉光CaS 验证码 密码 注册 登录 选线路",
    "08": "语音聊天 聊天键 查配方 移动 画框 翻译 F1 F7 手机按键",
    "09": "视频设置 远景 DH 地图同步 钠 FPS 性能 轻量模式 光影",
    "10": "游戏版本 自动更新 旧版本 升级进度 重启次数 过渡版 版本号没变",
    "10A": "更新失败 自动更新失败 升级失败 更新没反应 升级回退 保护 重新尝试自动更新 重试",
    "10B": "重装 存档丢失 导入旧资料 按键地图收藏恢复 换电脑 换手机 数据迁移 数据导入",
    "10C": "备份 空间不足 磁盘满了 删除重复文件 清理副本",
    "11": "误报 报毒 未知发布者 被删 风险提示 文件消失 隔离 拦截",
    "11A": "哈希 校验 SHA256 损坏 下错文件 文件不完整",
    "11B": "无法联网 防火墙 允许访问 网络权限",
    "12": "浏览器下载失败 国内网络 中国线路 卡住 ZIP打不开 无法解压 速度慢",
    "12A": "启动器安装失败 缺模组 缺Java 下载卡住 重复起名 重新填写版本名",
    "12B": "安卓崩溃 闪退 手机黑屏 安卓黑屏 渲染器 花屏 内存不够",
    "12C": "进不了服 超时 连接失败 直接连接 直接输入地址 断线 版本不匹配",
    "13": "求助 反馈 日志 崩溃报告 闪退日志 手机日志 报错",
    "13A": "走路掉帧 转头卡顿 低帧 网络延迟 性能测试 spark 帧率",
}
RELATED = {
    "00": "01 06 07 10",
    "01": "02 03 04 01A", "01A": "01B 01C 01D 02", "01B": "01A 11", "01C": "01A", "01D": "01A",
    "02": "07 12 12A 01A 11", "02B": "07 11 01A", "03": "07 12A", "04": "07 12A",
    "06": "07 12B 12A", "07": "08 12C", "08": "09 13A", "09": "13A 13",
    "10": "10A 10B 10C", "10A": "10 10B 13", "10B": "10C 13", "10C": "10B",
    "11": "11A 13", "11A": "11 13", "11B": "12C 13",
    "12": "11A 01A 12A", "12A": "12 13", "12B": "06 13", "12C": "07 13", "13A": "13",
}
KEY = re.compile(r"^(\d{2}[A-Z]?)[-· ]+(.+)$")
STAMP = re.compile(r"(\d+):([0-5]\d):([0-5]\d)[,.](\d{3})")


def read(path):
    return json.loads(path.read_text("utf-8-sig"))


def encode(data, kind):
    prefix = 'data:image/' + kind + ';base64'
    return ','.join([prefix,base64.b64encode(data).decode('ascii')])


def brand(directory):
    images = []
    for name, trusted in LOGOS.items():
        raw = (directory / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != trusted:
            raise ValueError("请使用已核对的 Motiquies 原版标志 " + name)
        images.append(encode(raw, "png"))
    return images


def cover(movie, second):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-nostdin", "-ss", str(second), "-threads", "1", "-i", str(movie),
        "-map", "0:v:0", "-an", "-frames:v", "1", "-filter_threads", "1", "-vf", "scale=1408:-2:flags=lanczos",
        "-c:v", "mjpeg", "-q:v", "3", "-threads", "1", "-f", "image2pipe", "-",
    ])
    if not raw.startswith(b"\xff\xd8"):
        raise ValueError("未取得片头实拍封面")
    return encode(raw, "jpeg")


def url(path, page):
    # HTML may be previewed outside the edition. Never put local absolute paths into it.
    relative = Path(os.path.relpath(path, page.parent)).as_posix()
    if relative.startswith("//") or ":" in relative:
        raise ValueError("离线目录和播放器需位于同一磁盘")
    return quote(relative, safe="/-._")


def probe(movie):
    result = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=avg_frame_rate,nb_frames,duration:chapter=start_time:chapter_tags=title",
        "-of", "json", str(movie),
    ]))
    video = result["streams"][0]
    if Fraction(video["avg_frame_rate"]) != 60:
        raise ValueError(f"{movie.name} 不是本版 60 帧成片")
    frames = int(video["nb_frames"])
    items = [[round(float(ch["start_time"]) * 60), ch["tags"]["title"].strip()] for ch in result.get("chapters", [])]
    return frames, items


def frame(stamp):
    m = STAMP.fullmatch(stamp)
    if not m:
        raise ValueError("无法识别字幕时间 " + stamp)
    h, m, s, ms = map(int, m.groups())
    return ((h * 60 + m) * 60 + s) * 60 + round(ms * 60 / 1000)


def parse_srt(path, total):
    cues = []
    for block in re.split(r"\n[ \t]*\n", path.read_text("utf-8-sig").strip()):
        lines = block.strip().splitlines()
        if lines and lines[0].strip().isdecimal():
            lines.pop(0)
        a, b = [frame(t.strip()) for t in lines.pop(0).split("-->")]
        words = "".join(x.strip() for x in lines).strip()
        if not words or not 0 <= a < b <= total or (cues and a < cues[-1][1]):
            raise ValueError(f"{path.name} 第 {len(cues)+1} 条字幕不在有效时间范围内")
        cues.append([a, b, words])
    return cues


def one(key, title, movie, proof, folder, page, hash_check, strict):
    work = proof.parent
    info = read(proof) if proof.is_file() else {}
    if strict and not info:
        raise ValueError("没有成片验收记录")
    if info and (info["episode"] != key or info["filename"] != movie.name):
        raise ValueError("成片文件名与验收记录不一致")
    if hash_check:
        with movie.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != info.get("sha256"):
            raise ValueError("成片和验收记录的 SHA-256 不一致")
    total, chapters = probe(movie)
    if info and (total != info["frames"] or (chapters and len(chapters) != info["chapters"])):
        raise ValueError("成片帧数或章节数与验收记录不一致")
    editing = work / "edit.json"
    edit = read(editing) if editing.is_file() else {}
    if edit and (edit.get("episode") != key or edit.get("frames") != total or
                 (chapters and edit.get("chapters") != chapters)):
        if strict:
            raise ValueError("分镜表已变化，请确认是否需要重新合成此集")
        print(f"{key} 分镜表有新改动，暂以当前已验收成片为准", file=sys.stderr)
        edit = {}
    chapters = chapters or edit.get("chapters", [])
    if (not chapters or chapters[0][0] != 0 or
        any(not name or not 0 <= a < total or (i and a <= chapters[i-1][0]) for i, (a, name) in enumerate(chapters))):
        raise ValueError("成片章节缺失或时间错误")
    if info and len(chapters) != info["chapters"]:
        raise ValueError("章节计数不符")
    subs = folder / "分集字幕"
    choices = [subs / (movie.stem + ext) for ext in (".zh-CN.srt", ".srt")]
    sub = next((s for s in choices if s.is_file()), None)
    internal = work / "text.srt"
    if strict and not sub:
        raise ValueError("交付目录缺少分集字幕")
    if not sub and not internal.is_file():
        raise ValueError("没有找到分集字幕")
    cues = parse_srt(sub or internal, total)
    if info and len(cues) != info["subtitles"]:
        raise ValueError("字幕条数与成片不一致")
    if strict and sub and edit and internal.exists() and parse_srt(internal, total) != cues:
        raise ValueError("交付字幕和分镜字幕不一致")
    # Edited map and actual film are synchronized. Expose its alternate destinations
    # only when the receiving episode is on disk. The player always runs a whole file.
    links = {s["key"][3:]:s["title"] for s in edit.get("stops", []) if s["key"].startswith("go-")}
    credit = [[round(c.get("start", 0)*60), c["title"], c.get("artist","")] for c in info.get("credit", [])]
    row = dict(k=key, title=title, file=url(movie, page), sub=url(sub, page) if sub else "",
               frames=total, chapters=chapters, cues=cues, tags=TAGS.get(key,""), credits=credit, branches=links)
    # Short examples are optional. A complete lesson never relies on a separate player.
    examples={
        '01A':('01A-卸载示例与重启复查','找卸载按钮，重启后检查'),
        '01D':('01D-弹窗定位实拍','用 VLC 举例，查弹窗来源'),
        '13':('从启动器找到游戏日志','用 PCL 找到 latest.log')
    }
    if key in examples:
        stem,title=examples[key]
        example=folder/"分镜样片"/(stem+'.mp4')
        if example.is_file():
            n,chap=probe(example)
            if strict:
                parse_srt(example.with_suffix('.srt'),n)
            row['example']=[url(example,page),title,n]
    companion=folder/"01A-软件下载辨认与卸载练习.html"
    if key in {"01A","01D"} and companion.is_file():
        row["practice"]=url(companion,page)+("#popup-locator" if key=="01D" else "#origin-questions")
    if "prism" in json.dumps(row, ensure_ascii=False).casefold():
        raise ValueError("中文播放器中出现未编入本版的启动器内容")
    return row


def collect(folder, root, page, full=False, hash_check=False):
    files = {}
    for movie in sorted((folder / "分集").glob("*.mp4")):
        match = KEY.fullmatch(movie.stem)
        if not match:
            continue
        key, title = match.groups()
        if key in files:
            raise ValueError(f"{key} 有多份成片，无法确定选用哪份")
        files[key] = movie, title.strip()
    rows, errors = [], []
    for key, (movie,title) in files.items():
        proof = root / key / "assembly" / "verified.json"
        try:
            rows.append(one(key,title,movie,proof,folder,page,hash_check,full))
        except (OSError, KeyError, IndexError, ValueError, subprocess.CalledProcessError) as exc:
            errors.append(f"{key}　{exc}")
    keys = {row["k"] for row in rows}
    if full and EXPECTED - keys:
        errors.append("未完成 " + "、".join(sorted(EXPECTED-keys)))
    if errors:
        raise ValueError("\n".join(errors))
    if not rows:
        raise ValueError("未找到可用分集")
    groups = [[name, desc, [k for k in part.split() if k in keys]] for name,desc,part in GROUPS]
    if keys - EXPECTED:
        groups.append(["其他分集", "", sorted(keys - EXPECTED)])
    groups = [g for g in groups if g[-1]]
    routes = []
    for code,label,summary,part in ROUTES:
        path = [k for k in part.split() if k in keys]
        if path and path[0] == part.split()[0]:
            routes.append([code,label,summary,path])
    for row in rows:
        wished = RELATED.get(row["k"],"").split() + list(row["branches"])
        row["related"] = list(dict.fromkeys(k for k in wished if k in keys and k!=row["k"] and
                                            not (row["k"].startswith("10") and k=="07")))
        row["branches"] = {k:t for k,t in row["branches"].items() if k in row["related"]}
    assert sorted(k for g in groups for k in g[-1]) == sorted(keys)
    return dict(episodes=rows, groups=groups, routes=routes), files


def generate(folder, root, art, page, *, full=False, hash_check=False, dry=False):
    folder, root, art, page = [Path(p).expanduser().resolve() for p in (folder, root, art, page)]
    if page.suffix.lower() != ".html":
        raise ValueError("请为播放器指定 .html 文件")
    data, files = collect(folder,root,page,full,hash_check)
    template = (HERE/"atlas_offline.html").read_text("utf8")
    still, motion = brand(art)
    cover_art = cover(files["00"][0],9) if "00" in files else ""
    # The page only inserts text with textContent. Escape markup at the data boundary too.
    serialized = (json.dumps(data,ensure_ascii=False,separators=(",",":"))
                  .replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026"))
    for token, value in (("%%BRAND_STILL%%",still), ("%%BRAND_MOTION%%",motion),
                         ("%%COVER%%",cover_art), ("%%EPISODES%%",serialized)):
        if template.count(token)!=1:
            raise ValueError("缺少或重复的模板位置 " + token)
        template=template.replace(token,value)
    rows = data["episodes"]
    if not dry:
        page.parent.mkdir(parents=True,exist_ok=True)
        part = page.with_name(f".{page.stem}-{os.getpid()}.tmp")
        try:
            with part.open("x",encoding="utf8",newline="\n") as stream:
                stream.write(template)
            part.replace(page)
        finally:
            part.unlink(missing_ok=True)
    print(json.dumps(dict(page=str(page),check=dry,episodes=[r["k"] for r in rows],
                          chapters=sum(len(r["chapters"]) for r in rows),
                          cues=sum(len(r["cues"]) for r in rows),size=len(template.encode())),
                     ensure_ascii=False))
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directory", type=Path, default=DELIVERY, help="含分集、分集字幕的目录")
    cli.add_argument("--root", type=Path, default=ROOT/"card-film", help="分集验收目录 card-film")
    cli.add_argument("--art", type=Path, default=PREVIOUS/"画面索引", help="已核对两份标志的目录")
    cli.add_argument("--output", type=Path, default=PREVIEW, help="默认只写入单独的审片目录")
    cli.add_argument("--complete", action="store_true", help="核对全套分集、验收记录及字幕，不允许缺集")
    cli.add_argument("--verify-hashes", action="store_true", help="另读一遍成片，核对验收 SHA-256")
    cli.add_argument("--check", action="store_true", help="只核对，不写播放器")
    args = cli.parse_args()
    generate(args.directory,args.root,args.art,args.output,full=args.complete,hash_check=args.verify_hashes,dry=args.check)
