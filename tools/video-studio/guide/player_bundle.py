"""Build the offline viewer, indexes and production sheets for the 16-episode guide."""

from __future__ import annotations
import quiet
from package_film import T, PART, cards, tc
from care import marked
import subprocess as sp, json, html, sys, hashlib, os, re, urllib.parse, zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

OUT = Path("deliver")
ORDER = sorted(T, key=lambda x: x.key)
IMAGES = OUT / "画面索引"
WEB = "https://motiquies.yuchan.moe/"


def fmt(frame):
    t = frame // 60
    hour, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return (f"{hour}:" if hour else "") + f"{m:02}:{s:02}"


def timed(f):
    return f"{f / 60:.3f}"


def sha(f):
    with f.open("rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()


thumb_times = [5.6, 17, 201, 93, 108, 150, 267, 227, 29, 69, 103, 223, 257, 321, 246, 345]


def movie(f, silent=False):
    return f.file.with_name(f.file.stem + ".silent.mp4") if silent else f.file


def still(f):
    source = movie(f, "--silent" in sys.argv)
    IMAGES.mkdir(exist_ok=True)
    for k, t, w in [("full", 9.23 if f.no == 0 else 2.63, 1440), ("mini", thumb_times[f.no], 320)]:
        dst = IMAGES / f"{f.key}-{k}.webp"
        if (
            dst.exists()
            and dst.stat().st_mtime > source.stat().st_mtime
            and "fresh" not in sys.argv
        ):
            continue
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-y",
                "-threads",
                "2",
                "-ss",
                str(t),
                "-i",
                source,
                "-map",
                "0:v:0",
                "-an",
                "-frames:v",
                "1",
                "-filter_threads",
                "1",
                "-vf",
                f"scale={w}:-2:flags=lanczos",
                "-c:v",
                "libwebp",
                "-quality",
                "88",
                "-compression_level",
                "5",
                "-threads",
                "1",
                dst,
            ],
            check=True,
        )
        assert dst.stat().st_size > 1000


def url(p):
    return urllib.parse.quote(p.relative_to(OUT).as_posix())


def dataset(silent=False):
    from labfilm import notes
    from sequences import ANNOTATIONS

    info = []
    for f in ORDER:
        tag = f.key
        meta, subs, index = cards(f)
        assert [row["title"] for row in index] == [r[1] for r in meta]
        for row in index:
            row["notices"] = [
                note.kind if (note := marked(cap)) else "" for a, b, cap in row["caps"]
            ]
        for k, row in zip(f.path, index[1:-1]):
            if k in notes:
                tips = [" · ".join([r[3], r[4], *r[5]]) for r in notes[k]]
            elif k in ANNOTATIONS:
                tips = [" · ".join([r.title, r.label, *r.lines]) for r in ANNOTATIONS[k]]
            else:
                continue
            assert len(tips) == len(row["caps"])
            row["tips"] = tips
        info.append(
            dict(
                k=tag,
                title=f.title,
                lead=f.lead,
                step=f.step,
                titleNext=T[f.nextid].key,
                frames=f.length,
                duration=fmt(f.length),
                file=url(movie(f, silent)),
                sub=url(f.sub),
                photo=url(IMAGES / (tag + "-full.webp")),
                small=url(IMAGES / (tag + "-mini.webp")),
                points=f.points,
                chapters=index,
            )
        )
    return info


def player(data):
    from wordmark import brand

    src = brand(Path("offline.html").read_text("utf8"), OUT)
    payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    assert src.count("__MQ_DATA__") == 1
    page = src.replace("__MQ_DATA__", payload)
    (OUT / "Start.html").write_text(page, "utf8")
    from practice import write

    write(OUT, data, pictures=not os.environ.get("MQ_PLAN_ONLY"))


def titles(info=None):
    first = [
        "海滨启程　·　Motiquies 3.5.0 入门指南",
        "先别删旧游戏或清除数据。退出游戏，备份原实例和本次日志。误删先查回收站和备份。",
        "找回旧设置看第 10 集。安全拦截看第 11 集。找日志看第 13 集。卸载前先看 01A。",
        "16 部视频可分开播放。每集都从 00:00 开始计时。",
        "解压全部文件后打开 Start.html。也可以直接打开「分集」里的 MP4。想认按钮，打开 01A-实拍找按钮.html。选工具时，打开 01A-软件替换对照与练习.html。",
        "",
    ]
    chapters = first.copy()
    text = first.copy()
    idx = dataset() if info is None else info
    for f, j in zip(ORDER, idx):
        heading = f"{f.key}　{f.title}　·　{j['duration']}"
        chapters.extend([heading, f.lead])
        text.extend([heading, f.lead, ""])
        for row in j["chapters"]:
            label = f"{fmt(row['t'])}　{row['title']}"
            chapters.append("  " + label)
            text.append("【" + label + "】")
            for jx, (a, b, cap) in enumerate(row["caps"]):
                tag = {"check": "【先核对】", "stop": "【先停一下】"}.get(row["notices"][jx], "")
                text.append(fmt(a) + "　" + tag + cap)
                if row.get("tips"):
                    text.append("        画面提示　" + row["tips"][jx])
            text.append("")
        chapters.append("")
        text.append("")
    (OUT / "chapters.txt").write_text("\n".join(chapters), "utf-8-sig", newline="\r\n")
    (OUT / "text-guide.txt").write_text("\n".join(text), "utf-8-sig", newline="\r\n")


if __name__ == "__main__":
    silent = "--silent" in sys.argv
    if silent or "shot" in sys.argv:
        for episode in ORDER:
            for p in (movie(episode, silent), episode.sub):
                if not p.is_file():
                    raise FileNotFoundError(f"Render {episode.key} before bundling: {p}")
    if "shot" in sys.argv:
        with ThreadPoolExecutor(3) as p:
            list(p.map(still, ORDER))
    if "index" in sys.argv:
        data = dataset(silent)
        player(data)
        titles(data)
        print(len(data), sum(len(j["chapters"]) for j in data), sum(j["frames"] for j in data))
