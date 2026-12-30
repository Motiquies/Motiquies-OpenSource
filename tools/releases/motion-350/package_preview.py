"""Build separate LOCAL evaluation copies. Never edit a running instance or publish."""

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OFFICIAL = "33414ee8f4fab6dda9049482af91b93fadacbfd37120ba7579632e06d38afacc"
BASE = "Motiquies 3.5.0"
LABEL = BASE + " Walk Test 2"
STEM = "Motiquies-3.5.0-Walk-Test-2"
MIGRATION = "motiquies-client-migration-0.3.27.jar"
EXTENSION = "motiquies-motion.jar"
MODS = "overrides/mods/"
KUBE = "overrides/kubejs/config/client.json"
AUTO = "overrides/config/motiquies-auto-update.txt"
CURRENT = "overrides/.motiquies-update/current"
FILE_TIME = (2026, 12, 31, 0, 0, 0)


def need(test, what):
    if not test:
        raise ValueError(what)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checksum(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def put(z, name, data):
    info = zipfile.ZipInfo(name, FILE_TIME)
    info.external_attr = (0o40755 if name.endswith("/") else 0o100644) << 16
    info.create_system = 3
    if name.endswith("/"):
        info.external_attr |= 16
    kind = (
        zipfile.ZIP_STORED
        if name.endswith((".jar", ".zip", ".png", ".ogg", "/"))
        else zipfile.ZIP_DEFLATED
    )
    z.writestr(
        info, data, compress_type=kind, compresslevel=6 if kind == zipfile.ZIP_DEFLATED else None
    )


def verify(path, expected):
    with zipfile.ZipFile(path) as z:
        need(sorted(z.namelist()) == sorted(expected), "inventory changed")
        for name, sha in expected.items():
            need(digest(z.read(name)) == sha, "entry changed: " + name)
    value = checksum(path)
    with path.with_suffix(".zip.sha256").open("x", encoding="ascii", newline="\n") as f:
        f.write(f"{value}  {path.name}\n")
    print(value, path.name, len(expected), "verified entries")


def edits(src, jars):
    mf = json.loads(src.read("manifest.json"))
    need(
        mf["name"] == BASE and mf["version"] == "3.5.0" and mf["overrides"] == "overrides",
        "pack mismatch",
    )
    need(src.read(CURRENT) == b"3.5.0\n", "base status mismatch")
    need(
        MODS + MIGRATION in src.namelist()
        and MODS + EXTENSION not in src.namelist()
        and AUTO not in src.namelist(),
        "unexpected files",
    )
    mf["name"], mf["version"] = LABEL, "3.5.0-walk.2"
    cfg = src.read(KUBE)
    old = b'"window_title": "Motiquies 3.5.0"'
    need(cfg.count(old) == 1, "unknown window title")
    return {
        "manifest.json": json.dumps(mf, ensure_ascii=False, indent=2).encode(),
        KUBE: cfg.replace(old, ('"window_title": "' + LABEL + '"').encode()),
        MODS + MIGRATION: jars[MIGRATION],
        MODS + EXTENSION: jars[EXTENSION],
        AUTO: b"off\n",
    }


def package(standard, built, destination):
    dest = destination.resolve()
    need(
        not dest.is_relative_to(HERE.parents[2]) and not dest.is_relative_to(built.resolve()),
        "choose an external directory",
    )
    need(not destination.exists() and not destination.is_symlink(), "output exists")
    need(checksum(standard) == OFFICIAL, "only the official 3.5.0 standard pack is supported")
    lock = json.loads((HERE / "motion.lock.json").read_bytes())
    need(
        lock["releaseEligible"] is False and set(lock["outputs"]) == {MIGRATION, EXTENSION},
        "unexpected build",
    )
    jars = {n: (built / n).read_bytes() for n in lock["outputs"]}
    need({n: digest(b) for n, b in jars.items()} == lock["outputs"], "build drift")
    with zipfile.ZipFile(standard) as src:
        files = src.namelist()
        need(len({n.casefold() for n in files}) == len(files) == 4887, "ambiguous input")
        need(
            digest(src.read(MODS + MIGRATION)) == lock["files"][MIGRATION], "unknown migration jar"
        )
        changes = edits(src, jars)
        dest.mkdir(parents=True)
        patch = dest / (STEM + "-JARs.zip")
        with zipfile.ZipFile(patch, "x") as z:
            for name, data in sorted(jars.items()):
                put(z, name, data)
        verify(patch, lock["outputs"])
        full = dest / (STEM + "-CurseForge.zip")
        expected = {}
        with zipfile.ZipFile(full, "x") as z:
            for name in sorted(set(files) | set(changes)):
                data = changes[name] if name in changes else src.read(name)
                put(z, name, data)
                expected[name] = digest(data)
        verify(full, expected)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("official", type=Path)
    cli.add_argument("built", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    package(args.official, args.built, args.output)
