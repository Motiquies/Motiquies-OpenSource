"""Finalize 3.4.1 stage metadata and install only locked upstream originals."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = {"upstream-input-locked", "pinned-upstream-input", "upstream-server-original"}
VERSION_FIELDS = {
    "overrides/.motiquies-update/current": (b"3.4.0-RC8\n", b"3.4.0-RC9\n"),
    "overrides/kubejs/config/client.json": (b'"Motiquies 3.4.0"', b'"Motiquies 3.4.1"'),
}


def json_file(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def checked_path(root, relative):
    path = root / relative
    if not path.is_relative_to(root) or path.resolve() != path:
        raise ValueError(f"Unexpected staging path: {relative}")
    return path


def file_digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def matches(data, target):
    return len(data) == target["bytes"] and hashlib.sha256(data).hexdigest() == target["sha256"]


def upstream_targets(index, manifests):
    with index.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["sourceCategory"] not in UPSTREAM:
                continue
            name = row["file"]
            if not name.lower().endswith(".jar") or not re.fullmatch(r"[^/\\:\x00-\x1f]+", name):
                raise ValueError(f"Unexpected upstream JAR name: {name}")
            for side, prefix in (("client", "overrides/mods/"), ("server", "mods/")):
                digest = row[f"{side}SHA256"]
                relative = prefix + name
                target = manifests[side].get(relative)
                if not digest or target is None:
                    # The client launcher dependency is outside the packaged overrides.
                    continue
                if digest != target["sha256"] or not row["canonicalSource"]:
                    raise ValueError(f"Upstream target disagrees with the release lock: {side} {name}")
                yield side, relative, target


def finalize(staging, registry, upstream_dirs):
    stage = staging.resolve(strict=True)
    if not (stage / "client" / "overrides").is_dir() or not (stage / "server").is_dir():
        raise ValueError("Expected separate client and server staging directories")
    manifests = {
        "client": json_file(registry / "release-3.4.1-client-manifest.json")["overrides"],
        "server": json_file(registry / "release-3.4.1-server-manifest.json")["files"],
    }
    replacements = []
    for name, (old, new) in VERSION_FIELDS.items():
        path = checked_path(stage, "client/" + name)
        data = path.read_bytes()
        target = manifests["client"][name]
        if matches(data, target):
            continue
        new_data = data.replace(old, new)
        if data.count(old) != 1 or not matches(new_data, target):
            raise ValueError(f"Version metadata is different from the known 3.4.0 baseline: {name}")
        replacements.append((path, new_data))

    wanted = {}
    for side, relative, target in upstream_targets(registry / "release-3.4.1-mod-source-index.csv", manifests):
        path = checked_path(stage, f"{side}/{relative}")
        if path.exists():
            if path.stat().st_size != target["bytes"] or file_digest(path) != target["sha256"]:
                raise ValueError(f"Existing upstream JAR does not match its lock: {side} {relative}")
            continue
        wanted[path] = (target["bytes"], target["sha256"])

    originals = {}
    needed = set(wanted.values())
    sizes = {length for length, _ in needed}
    for directory in upstream_dirs:
        directory = directory.resolve(strict=True)
        if not directory.is_dir() or directory.is_relative_to(stage) or stage.is_relative_to(directory):
            raise ValueError("Provide directories of upstream originals outside the staging tree")
        for candidate in sorted(directory.rglob("*.jar")):
            if not candidate.is_file() or candidate.resolve() != candidate:
                continue
            length = candidate.stat().st_size
            if length not in sizes:
                continue
            identity = (length, file_digest(candidate))
            if identity in needed:
                originals.setdefault(identity, candidate)

    for path, data in replacements:
        with NamedTemporaryFile(dir=path.parent, prefix=".release-metadata-", delete=False) as stream:
            temp = Path(stream.name)
            stream.write(data)
        try:
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    installed = 0
    missing = []
    for path, identity in sorted(wanted.items()):
        if identity not in originals:
            missing.append(path.relative_to(stage).as_posix())
            continue
        data = originals[identity].read_bytes()
        if not matches(data, {"bytes": identity[0], "sha256": identity[1]}):
            raise ValueError("Upstream input changed during staging")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)
        installed += 1
    return len(replacements), installed, missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staging", type=Path, required=True)
    parser.add_argument("--upstream-dir", type=Path, action="append", default=[],
                        help="Directory of originally published upstream JARs, scanned by size and digest")
    parser.add_argument("--require-upstream", action="store_true",
                        help="Exit with status 2 when an unchanged upstream JAR is still missing")
    args = parser.parse_args()
    metadata, jars, missing = finalize(args.staging, ROOT / "registry", args.upstream_dir)
    print(f"Updated {metadata} release metadata files, installed {jars} upstream JARs.")
    for path in missing:
        print("Missing unchanged upstream JAR:", path)
    if missing and args.require_upstream:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
