"""Apply the verified 3.4.0/3.4.1 text and default overlays to a staged client build.

The 63 tracked upstream KubeJS text files are not redistributed in this
repository. Supply one or more --upstream-cache directories (for example a
directory holding the locked Mechanomania archives or extracted upstream
files); each file is located by byte length and SHA-256.
"""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, BadZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "archive/rc4c-handoff/rebuild-baseline"


def read_json(path):
    """Read a UTF-8 JSON file from disk."""
    return json.loads(path.read_bytes())


def checked_file(root, relative):
    """Resolve a slash-separated staged path and reject escapes or symlinks."""
    path = root.joinpath(*relative.split("/"))
    if not path.is_relative_to(root) or path.resolve() != path:
        raise ValueError(f"Unexpected staged path: {relative}")
    return path


def sha256_bytes(data):
    """Return the lowercase SHA-256 hex digest of a byte string."""
    return hashlib.sha256(data).hexdigest()


def locate_upstream(caches, wanted):
    """Return {release_name: bytes} for tracked files found in user caches.

    wanted maps release path -> (bytes, sha256). Regular files and ZIP/JAR
    members are checked; nothing is read from the repository itself.
    """
    found = {}
    sizes = {size for size, _ in wanted.values()}
    for cache in caches:
        cache = cache.resolve(strict=True)
        # Scan each user-supplied cache deterministically, files and archive members alike.
        for path in sorted(cache.rglob("*")):
            if not path.is_file() or path.is_symlink():
                continue
            try:
                size = path.stat().st_size
            except OSError:
                continue
            if path.suffix.lower() in (".zip", ".jar"):
                # Inspect archive members whose uncompressed size could match a wanted file.
                try:
                    with ZipFile(path) as archive:
                        for info in archive.infolist():
                            if info.is_dir() or info.file_size not in sizes:
                                continue
                            data = archive.read(info)
                            digest = sha256_bytes(data)
                            for name, (need_size, need_digest) in wanted.items():
                                if name not in found and need_size == len(data) and need_digest == digest:
                                    found[name] = data
                except (BadZipFile, OSError, RuntimeError):
                    pass
            elif size in sizes:
                # Plain files are matched by size first, then by exact SHA-256.
                try:
                    data = path.read_bytes()
                except OSError:
                    continue
                digest = sha256_bytes(data)
                for name, (need_size, need_digest) in wanted.items():
                    if name not in found and need_size == len(data) and need_digest == digest:
                        found[name] = data
        if len(found) == len(wanted):
            break
    missing = sorted(set(wanted) - set(found))
    if missing:
        raise ValueError("Missing tracked upstream files in --upstream-cache: " + ", ".join(missing))
    return found


def run():
    """Verify pinned text sources and stage/remove files in a client build."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staging", type=Path, help="Client build output directory")
    parser.add_argument("--upstream-cache", type=Path, action="append", default=[],
                        help="Directory searched for the 63 locked upstream KubeJS files (repeatable)")
    args = parser.parse_args()
    root = args.staging.resolve(strict=True)
    if not (root / "manifest.json").is_file() or not (root / "overrides").is_dir():
        parser.error("Expected a staged CurseForge client build")
    plan = read_json(BASE / "stable-client-text-plan.json")
    stable = read_json(BASE / "stable-3.4.0-client.json")["overrides"]
    old = read_json(ROOT / "rebuild/from-upstream/client.json")
    # A staged file may already match the 3.4.0 rebuild or the reviewed 3.4.1 manifest.
    release_manifest = ROOT / "registry/release-3.4.1-client-manifest.json"
    allow_341 = {}
    if release_manifest.is_file():
        allow_341 = {name: item["sha256"] for name, item in read_json(release_manifest)["overrides"].items()}
    writes, removals = [], []
    tracked = read_json(BASE / "stable-client-tracked-config.json")
    tracked_names = tracked.get("files", tracked)
    if isinstance(tracked_names, dict):
        tracked_names = list(tracked_names)
    defaults = BASE / "stable-client-text"
    source_names = plan.get("sourceNames", {})
    if source_names.keys() - set(plan["write"]):
        raise ValueError("Source name override has no release destination")
    # Archived defaults cover files that are tracked in this repository.
    sources = {
        name: checked_file(defaults, source_names.get(name, name.removeprefix("overrides/")))
        for name in plan["write"] if name not in tracked_names
    }
    archive_root = ROOT / "archive/migration-baseline/pack"
    archive_sources = plan.get("archiveSources", {})
    if archive_sources.keys() - sources.keys() and archive_sources.keys() - set(tracked_names):
        raise ValueError("Invalid archived configuration destinations")
    for name, source in archive_sources.items():
        candidate = checked_file(archive_root, source)
        if candidate.is_file():
            sources[name] = candidate
    wanted = {}
    for name in tracked_names:
        if name not in stable:
            raise ValueError(f"Tracked upstream file is not in the stable release manifest: {name}")
        wanted[name] = (stable[name]["bytes"], stable[name]["sha256"])
    # Tracked upstream KubeJS files are not redistributed; locate them in user caches.
    needed = {name: spec for name, spec in wanted.items() if name not in sources}
    if needed:
        if not args.upstream_cache:
            parser.error("Tracked upstream KubeJS files need at least one --upstream-cache directory")
        for name, data in locate_upstream(args.upstream_cache, needed).items():
            expected = stable[name]
            digest = sha256_bytes(data)
            if len(data) != expected["bytes"] or digest != expected["sha256"]:
                raise ValueError(f"Incorrect upstream text: {name}")
            dest = checked_file(root, name)
            if dest.exists():
                current = sha256_bytes(dest.read_bytes())
                # Refuse unexplained staged inputs while accepting known baseline bytes.
                if current != digest and (name not in old or current != old[name][0]) and current != allow_341.get(name):
                    raise ValueError(f"Unexpected staged input: {name}")
            writes.append((dest, data))
    for name, source in sources.items():
        data = source.read_bytes()
        expected = stable[name]
        digest = sha256_bytes(data)
        if len(data) != expected["bytes"] or digest != expected["sha256"]:
            raise ValueError(f"Incorrect release text: {name}")
        dest = checked_file(root, name)
        if dest.exists():
            current = sha256_bytes(dest.read_bytes())
            if current != digest and (name not in old or current != old[name][0]) and current != allow_341.get(name):
                raise ValueError(f"Unexpected staged input: {name}")
        writes.append((dest, data))
    for name, digest in plan["remove"].items():
        path = checked_file(root, name)
        if path.exists():
            # Only remove retired themes whose bytes still match the pinned plan.
            if sha256_bytes(path.read_bytes()) != digest:
                raise ValueError(f"Unexpected retired theme input: {name}")
            removals.append(path)
    for path, data in writes:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    for path in removals:
        path.unlink()
    print(f"Verified {len(writes)} stable text files; removed {len(removals)} retired themes")


if __name__ == "__main__":
    run()
