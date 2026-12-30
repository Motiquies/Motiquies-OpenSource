"""Rebuild a preview in an empty lab only. Never write to any game directory."""

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "modules" / "client-data-migration" / "src"
BRIDGE = HERE.parent / "bridge-350"
PKG = "org/motiquies/client"
NAMES = ("LocalMapObservations", "NativeMapMemory")
MOTION = "motiquies-motion.jar"
MIGRATION = "motiquies-client-migration-0.3.27.jar"


def require(condition, error):
    if not condition:
        raise ValueError(error)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def patched(text, patch):
    """Apply a reviewed unified diff exactly, without fuzzy matching or file operations."""
    src = text.splitlines(keepends=True)
    out, cursor = [], 0
    old = new = 0
    found = False
    for line in patch.splitlines(keepends=True)[2:]:
        if line.startswith("@@"):
            require(old == new == 0, "truncated hunk")
            m = re.fullmatch(r"@@ -(\d+),(\d+) \+(\d+),(\d+) @@\n", line)
            require(m, "unexpected patch header")
            pos, old, target, new = map(int, m.groups())
            require(cursor < pos <= len(src), "patch offset")
            out.extend(src[cursor : pos - 1])
            cursor = pos - 1
            require(target == len(out) + 1, "patch target")
            found = True
            continue
        require(found and line[0] in " +-", "patch data")
        if line[0] != "+":
            require(old > 0 and src[cursor] == line[1:], "source drift")
            cursor += 1
            old -= 1
        if line[0] != "-":
            require(new > 0, "unexpected inserted line")
            out.append(line[1:])
            new -= 1
    require(found and old == new == 0, "incomplete patch")
    return "".join(out + src[cursor:])


def checked(path, expected):
    data = path.read_bytes()
    require(digest(data) == expected, "SHA-256 mismatch " + path.name)
    return data


def tool(jdk, name):
    return str(Path(jdk) / (name + (".exe" if os.name == "nt" else "")))


def compile_files(env, files, out, extra):
    out.mkdir()
    cp = os.pathsep.join([*env["cp"], *map(str, extra)])
    args = ["--release", "21", "-proc:none", "-encoding", "UTF-8", "-cp", cp, "-d", str(out)]
    sources = [
        str(f) for f in sorted(files, key=lambda p: tuple(part.casefold() for part in p.parts))
    ]
    require(sources, "missing source")
    # Use an argfile so a long SDK or local path cannot hit the Windows command limit.
    params = out.parent / (out.name + ".args")
    with params.open("w", encoding="utf-8", newline="\n") as fp:
        for a in args + sources:
            require(not any(ch in a for ch in '\n\r"'), "invalid compiler path")
            fp.write('"' + a.replace("\\", "/") + '"\n')
    subprocess.run(
        [tool(env["jdk"], "javac"), "-J-Dfile.encoding=UTF-8", "@" + str(params)], check=True
    )
    return {p.relative_to(out).as_posix(): p.read_bytes() for p in out.rglob("*.class")}


def rebuild_migration(env, lock, mods, tmp):
    old = mods / MIGRATION
    source = SOURCE / "main/java" / PKG
    folder = tmp / "short-reads"
    folder.mkdir()
    for name in NAMES:
        file = name + ".java"
        info = lock["source"][file]
        text = checked(source / file, info["old"]).decode("utf-8").replace("\r\n", "\n")
        revision = patched(text, (HERE / "patches" / (file + ".patch")).read_text("utf-8"))
        require(digest(revision.encode()) == info["new"], "patched source drift " + file)
        (folder / file).write_bytes(revision.encode())
    extra = [old, mods / lock["modules"]["xaeroworldmap"]]
    base = compile_files(env, [source / (n + ".java") for n in NAMES], tmp / "base", extra)
    case = compile_files(env, folder.glob("*.java"), tmp / "case", extra)
    require(set(base) == set(case) == set(lock["classes"]), "class inventory drift")
    with zipfile.ZipFile(old) as z:
        require(len(set(z.namelist())) == len(z.namelist()), "duplicate class or resource")
        require(
            not any(n.upper().endswith((".SF", ".RSA", ".EC", ".DSA")) for n in z.namelist()),
            "signed input",
        )
        for key, b in base.items():
            require(b == z.read(key), "unmodified source does not match release " + key)
        with zipfile.ZipFile(tmp / MIGRATION, "w") as dest:
            for entry in z.infolist():
                data = z.read(entry)
                dest.writestr(entry, case.get(entry.filename, data))
    with zipfile.ZipFile(old) as before, zipfile.ZipFile(tmp / MIGRATION) as after:
        require(before.namelist() == after.namelist(), "changed resources")
        changed = {n for n in before.namelist() if before.read(n) != after.read(n)}
        require(
            changed == {PKG + "/" + name + ".class" for name in NAMES}, "unexpected class change"
        )


def dependency(mods, info, dest):
    data = (mods / info["container"]).read_bytes()
    for item in info["path"]:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            data = z.read(item)
    require(digest(data) == info["sha256"], "nested dependency drift")
    dest.write_bytes(data)
    return dest


def extension(env, lock, mods, tmp):
    src = HERE / "src/main"
    extras = [mods / n for n in lock["modules"].values()]
    extras.extend(
        dependency(mods, item, tmp / (name + ".jar")) for name, item in lock["embedded"].items()
    )
    classes = tmp / "extension"
    compile_files(env, (src / "java").rglob("*.java"), classes, extras)
    paths = set()
    with zipfile.ZipFile(tmp / MOTION, "w") as z:
        for root in [src / "resources", classes]:
            # Preserve the reference order and ZIP creator even when rebuilt on Unix.
            for file in sorted(
                root.rglob("*"), key=lambda p: tuple(part.casefold() for part in p.parts)
            ):
                if file.is_file():
                    path = file.relative_to(root).as_posix()
                    require(path not in paths and not file.is_symlink(), "extension path")
                    paths.add(path)
                    entry = zipfile.ZipInfo(path, date_time=(2026, 1, 1, 0, 0, 0))
                    entry.create_system = 0
                    data = file.read_bytes()
                    if root != classes:
                        # Match the exact resource bytes of the Windows preview.
                        data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                    z.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return extras


def regression(env, tmp, extras):
    checks = sorted((HERE / "test").glob("*.java"))
    test_dir = SOURCE / "test/java" / PKG
    selected = [
        "MapFreshnessJournal",
        "MapObservationClock",
        "MapTileFreshness",
        "NativeMapCommit",
        "NativeMapMerge",
        "NativeMapReloadQueue",
        "NativeMapWriteRequest",
        "NativeReloadNoticeQueue",
        "NativeXaeroRegionCodec",
    ]
    support = [tmp / MIGRATION, tmp / MOTION, *[p for p in extras if p.name != MIGRATION]]
    target = tmp / "tests"
    compile_files(env, checks + [test_dir / (k + "Test.java") for k in selected], target, support)
    cp = os.pathsep.join([str(target), *map(str, support), *env["cp"]])
    names = ["org.motiquies.motion." + p.stem for p in checks]
    names.extend("org.motiquies.client." + k + "Test" for k in selected)
    params = tmp / "qa.args"
    params.write_bytes(('-ea\n-cp\n"' + cp.replace("\\", "/") + '"\n').encode())
    for case in names:
        subprocess.run(
            [tool(env["jdk"], "java"), "@" + str(params), case], cwd=tmp, check=True, timeout=90
        )
    print("Passed", len(names), "test programs")


def build(settings, mods, destination):
    sys.path.insert(0, str(BRIDGE))
    from build_bridge import verify_inputs

    lock = json.loads((HERE / "motion.lock.json").read_bytes())
    env = verify_inputs(json.loads(settings.read_bytes()))
    dest = destination.resolve()
    mods = mods.resolve()
    require(not dest.exists(), "output directory already exists")
    require(
        not any(p == dest or p in dest.parents for p in [ROOT, mods, mods.parent]),
        "use separate lab",
    )
    require(set(lock["modules"].values()) == set(lock["files"]), "incomplete input pin")
    for name, expected in lock["files"].items():
        checked(mods / name, expected)
    dest.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(prefix="motion-", dir=dest.parent) as td:
        tmp = Path(td)
        rebuild_migration(env, lock, mods, tmp)
        extras = extension(env, lock, mods, tmp)
        for name in (MIGRATION, MOTION):
            checked(tmp / name, lock["outputs"][name])
        regression(env, tmp, extras)
        dest.mkdir()
        for name in (MIGRATION, MOTION):
            (tmp / name).rename(dest / name)
            print(lock["outputs"][name], name)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("operator", type=Path, help="External JSON with absolute jdk and sdk paths")
    cli.add_argument("mods", type=Path, help="Read-only source of 3.5.0 client inputs")
    cli.add_argument("output", type=Path, help="New output directory")
    args = cli.parse_args()
    build(args.operator, args.mods, args.output)
