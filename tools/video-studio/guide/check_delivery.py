"""Read-only audit of the tutorial ZIP and a working or extracted copy. Python 3.12 stdlib."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
STEM = "Motiquies-3.5.0-入门指南-16集.zip"
PREFIX = "Motiquies 入门指南 3.5.0/"
EPISODES = "00 01 01A 02 02B 03 04 05 06 07 08 09 10 11 12 13".split()


def check(condition, location):
    if not condition:
        raise ValueError(f"未通过核对  {location}")


def digest(handle):
    return hashlib.file_digest(handle, "sha256").hexdigest()


def fingerprint(path):
    with path.open("rb") as file:
        return digest(file)


def verify(directory: Path, archive: Path):
    receipt = json.loads((ROOT / "proof/delivery-summary.json").read_text("utf-8"))
    sha_sidecar = archive.with_name(archive.name + ".sha256").read_text("utf-8-sig").strip()
    check(sha_sidecar == f"{receipt['digest']}  {archive.name}", sha_sidecar)
    check(
        archive.stat().st_size == receipt["bytes"] and fingerprint(archive) == receipt["digest"],
        archive,
    )
    sums = "SHA256SUMS.txt"
    # Read paths only from the verified archive. Never extract or execute archive members here.
    with ZipFile(archive) as bundle:
        target = PREFIX + sums
        sums_data = bundle.read(target)
        entries = {sums: hashlib.sha256(sums_data).hexdigest()}
        for line in sums_data.decode("utf-8-sig").splitlines():
            value, name = line.split("  ", 1)
            check(name not in entries and re.fullmatch("[a-f0-9]{64}", value), name)
            check(
                name
                and "\\" not in name
                and ":" not in name
                and not {".", "..", ""}.intersection(name.split("/")),
                name,
            )
            entries[name] = value
        check(len(entries) == receipt["files"] == len(bundle.infolist()), "归档条数")
        check(set(bundle.namelist()) == {PREFIX + name for name in entries}, "归档路径")
        for name, expected in entries.items():
            path = directory / name
            check(
                path.is_file() and directory in path.resolve().parents and not path.is_symlink(),
                name,
            )
            check(fingerprint(path) == expected, path)
            with bundle.open(PREFIX + name) as file:
                check(digest(file) == expected, PREFIX + name)

    proof = ROOT / "proof"
    decoded = json.loads((proof / "decoded.json").read_text("utf-8"))
    qa = json.loads((proof / "play/report.json").read_text("utf-8"))
    check(not qa["problems"] and not qa["messages"] and len(qa["checks"]) >= 58, "浏览器记录")
    check(len(decoded) == len(EPISODES) == len(qa["playback"]) == receipt["films"], "集数")
    totals = {"frames": 0, "chapters": 0, "subtitles": 0}
    for key, record, played in zip(EPISODES, decoded, qa["playback"], strict=True):
        report = json.loads((proof / f"verify-{key}.json").read_text("utf-8"))
        for field in totals:
            totals[field] += report[field]
        check(record == [key, report["frames"], []], f"{key} 解码记录")
        check(
            played == [key, report["chapters"], report["frames"], totals["chapters"]], f"{key} 章节"
        )
        (film,) = [
            name for name in entries if name.startswith(f"分集/{key}-") and name.endswith(".mp4")
        ]
        sub = f"分集字幕/{Path(film).stem}.zh-CN.srt"
        check(entries[film] == report["sha256"] and entries[sub] == report["subsha"], film)
        text = (directory / sub).read_text("utf-8-sig")
        check(text.count(" --> ") == report["subtitles"], sub)
        check(not report["midQuiet"] and report["truePeakDb"] < -0.65, f"{key} 音频")
        check(all(f"画面索引/{key}-{size}.webp" in entries for size in ("full", "mini")), key)
    check(all(receipt[k] == v for k, v in totals.items()), "验收汇总")
    print(
        f"{len(entries)} files matched, {len(EPISODES)} episodes, {len(qa['checks'])} recorded player checks"
    )
    print(totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=ROOT / "deliver")
    parser.add_argument("--archive", type=Path, default=ROOT / STEM)
    args = parser.parse_args()
    verify(args.directory.resolve(), args.archive.resolve())
