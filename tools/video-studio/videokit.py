"""Prepare an isolated directory for Motiquies film production. No network access."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
FOCUS = Path("v2/focus")
TEXT = {".py", ".json", ".txt", ".html", ".csv", ".md"}


def read(name):
    return json.loads((HERE / name).read_text("utf-8"))


def child(base, key):
    """Manifest names are relative, never links, alternate data streams or devices."""
    rel = PurePosixPath(key)
    if (
        not rel.parts
        or str(rel) != key
        or rel.is_absolute()
        or ".." in rel.parts
        or "\\" in key
        or ":" in key
    ):
        raise ValueError(f"Invalid media key {key}")
    if any(
        any(ord(c) < 32 or c in '<>|"?*' for c in x)
        or x.rstrip(" .") != x
        or x.split(".")[0].upper() in RESERVED
        for x in rel.parts
    ):
        raise ValueError(f"Invalid path segment in {key}")
    path = base
    for part in rel.parts:
        path /= part
        if path.is_symlink() or (
            path.exists() and getattr(path.lstat(), "st_file_attributes", 0) & 1024
        ):
            raise ValueError(f"Refusing redirected media path {key}")
    if not path.resolve().is_relative_to(base.resolve()):
        raise ValueError(f"Media path leaves root {key}")
    return path


RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"{p}{i}" for p in ("COM", "LPT") for i in range(10))}


def unique_names(pairs):
    parsed = {}
    for name, path in pairs:
        if name in parsed:
            raise ValueError("Duplicate alias in local map")
        parsed[name] = path
    return parsed


def read_map(filename, project):
    data = json.loads(filename.read_text("utf-8-sig"), object_pairs_hook=unique_names)
    required = {f["path"] for f in read(project + "-inputs.json")["files"]}
    if not isinstance(data, dict) or set(data) != required:
        raise ValueError("Local map must cover exactly the paths in the input manifest")
    return data


def mapped(base, name):
    if not isinstance(name, str) or not name or name.startswith(("//", chr(92) * 2)):
        raise ValueError("Expected a local path")
    src = Path(name)
    path = src if src.is_absolute() else base / src
    if any(
        p.is_symlink() or getattr(p.lstat(), "st_file_attributes", 0) & 1024
        for p in (path, *path.parents)
        if p.exists()
    ):
        raise ValueError("Linked file in local map")
    return path


def assets(project, root, mapping=None):
    entries = read(project + "-inputs.json")["files"]
    if not entries:
        raise ValueError("Empty visual manifest")
    seen = set()
    files, issues = [], []
    for row in entries:
        k = row["path"]
        src = child(root, k)
        if mapping is not None:
            src = mapped(root, mapping[k])
        known_camera = project == "promo" and k in {"take/summer60.csv", "take/summer60.zbuf"}
        if not known_camera and Path(k).suffix.lower() not in {
            ".mov",
            ".mp4",
            ".png",
            ".webp",
            ".jpg",
            ".jpeg",
        }:
            raise ValueError(f"Unexpected type {k}")
        if k.casefold() in seen:
            raise ValueError(f"Duplicate media key {k}")
        seen.add(k.casefold())
        if not src.is_file():
            issues.append("missing " + k)
        elif src.stat().st_size != row["bytes"]:
            issues.append("size " + k)
        else:
            with src.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != row["sha256"]:
                    issues.append("digest " + k)
        files.append((src, k, row["sha256"]))
    if issues:
        raise ValueError(
            f"{len(issues)} input(s) unavailable or changed\n" + "\n".join(issues[:12])
        )
    return files


def outside(dest):
    path = dest.resolve()
    if path.is_relative_to(HERE) or any((p / ".git").exists() for p in (path, *path.parents)):
        raise ValueError("Choose an output directory outside Git")
    if path.exists() or dest.is_symlink():
        raise FileExistsError(f"Choose a new path, refusing to overwrite {dest}")
    return path


def prepare(dest, media=None, project="guide", local_map=None):
    dest = outside(dest)
    if project not in {"promo", "guide"} or (media and local_map):
        raise ValueError("Choose one supported project and one input source")
    if local_map:
        files = assets(project, local_map.resolve(strict=True).parent, read_map(local_map, project))
    else:
        files = assets(project, media.resolve(strict=True)) if media else []
    dest.mkdir(parents=True)
    target = dest / FOCUS if project == "guide" else dest
    source = HERE / project
    for item in sorted(source.rglob("*")):
        if not item.is_file() or item.suffix not in TEXT:
            continue
        k = item.relative_to(source).as_posix()
        child(source, k)
        new = child(target, k)
        new.parent.mkdir(exist_ok=True, parents=True)
        with new.open("xb") as f:
            f.write(item.read_bytes())
    if project == "guide":
        (target / "proof").mkdir(exist_ok=True)
    for original, key, sha in files:
        new = child(dest, key)
        new.parent.mkdir(parents=True, exist_ok=True)
        with original.open("rb") as src, new.open("xb") as out:
            shutil.copyfileobj(src, out, length=1024 * 1024)
        with new.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(f"Source changed during copy {key}")
    return target


def run(root, args, plan=False):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    for var in ["MQ_PLAN_ONLY", "MQ_AUDIO", "MQ_FONTS", "MQ_WELCOME", "MQ_LOGO_MOV", "PYTHONOPTIMIZE"]:
        env.pop(var, None)
    if plan:
        env["MQ_PLAN_ONLY"] = "1"
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    process = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", *args],
        cwd=root,
        env=env,
        creationflags=flags,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf8",
        errors="replace",
    )
    if process.stdout:
        print(process.stdout.rstrip())
    process.check_returncode()


def check_guide(dest):
    focus = prepare(dest)
    run(HERE / "promo", ["test_edit.py"])
    run(HERE / "spell", ["test_timeline.py"])
    run(focus, ["export_timeline.py"], plan=True)
    run(focus, ["test_motion.py"], plan=True)
    run(focus, ["check_links.py"], plan=True)
    expected = read("guide-checks.json")
    current = json.loads((focus / "timeline.json").read_text("utf8"))
    if current != expected:
        raise ValueError(f"Timeline changed. Inspect subtitles and chapters in {focus}")
    run(focus, ["test_mouse.py"], plan=True)
    run(focus, ["test_trails.py"], plan=True)
    run(focus, ["test_trail_delivery.py"], plan=True)
    print(
        f"Verified {len(current['srt'])} scripts at {current['frame_rate']} fps, "
        f"{current['frames']} frames, {current['chapters']} chapters, {current['subtitles']} cues"
    )


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    choices = cmd.add_subparsers(dest="command", required=True)
    c = choices.add_parser("check", help="Validate source without any original media")
    c.add_argument("--out", type=Path, help="Write the subtitles, chapters and reports here")
    p = choices.add_parser("prepare", help="Make an external working copy")
    p.add_argument("--project", choices=["guide", "promo"], default="guide")
    p.add_argument("--out", type=Path, required=True)
    src = p.add_mutually_exclusive_group()
    src.add_argument("--map", type=Path, help="Private JSON of input aliases to local paths")
    src.add_argument("--media", type=Path, help="Root with the licensed, original visuals")
    o = choices.add_parser("preview", help="Render the silent mouse motion study")
    o.add_argument("--out", type=Path, required=True)
    args = cmd.parse_args()
    if not __debug__:
        raise RuntimeError("Run Python with assertions enabled")
    if args.command == "prepare":
        work = prepare(args.out, args.media, args.project, args.map)
        if args.project == "promo" and (args.media or args.map):
            run(work, ["camera.py", "--verify", "take"])
        print(work)
    elif args.command == "preview":
        video = outside(args.out)
        if video.suffix.lower() != ".mp4":
            raise ValueError("Use an MP4 output name")
        video.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="mq-mouse-") as d:
            run(prepare(Path(d) / "guide"), ["mouse_preview.py", str(video)], plan=True)
    elif args.out:
        check_guide(args.out)
    else:
        with tempfile.TemporaryDirectory(prefix="mq-edit-") as d:
            check_guide(Path(d) / "guide")


if __name__ == "__main__":
    main()
