"""Apply the pinned 3.4.1 client overrides that the clean rebuild does not generate.

The overlay contains published client configuration, KubeJS language files and
four external resource/shader zip files. Text/config sources are archived under
archive/rc4c-handoff/rebuild-baseline/release-3.4.1-client-overlay. External zip
inputs are located by size and SHA-256 in a user-supplied cache directory, so
they can come from the official client archive or another authorized copy.
"""
import argparse
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "archive/rc4c-handoff/rebuild-baseline/release-3.4.1-client-overlay"


def checked_file(root, relative):
    """Resolve a slash-separated overlay path and reject escapes or symlinks."""
    path = root.joinpath(*relative.split("/"))
    # The resolved path must remain under root and must not traverse a symlink.
    if not path.is_relative_to(root) or path.resolve() != path:
        raise ValueError(f"Unexpected staged path: {relative}")
    return path


def load_manifest(base=BASE):
    """Load and validate the pinned 3.4.1 client overlay manifest."""
    manifest = json.loads((base / "manifest.json").read_bytes())
    if manifest.get("schema") != 1 or manifest.get("release") != "3.4.1":
        raise ValueError("Unsupported 3.4.1 client overlay manifest")
    if manifest.get("containerPrefix", "overrides/") != "overrides/":
        raise ValueError("Unexpected overlay container prefix")
    files = manifest.get("files")
    if not isinstance(files, dict) or not files:
        raise ValueError("Empty 3.4.1 client overlay")
    return manifest


def overlay_source(base, release_path, entry, source_names):
    """Return the archived source path for a release destination, honoring renames."""
    return checked_file(base, source_names.get(release_path, release_path.removeprefix("overrides/")))


def find_external(cache_root, entry):
    """Locate an external input in the cache by exact byte size and SHA-256."""
    cache_root = cache_root.resolve(strict=True)
    # Walk deterministically; skip symlinks and anything whose size differs first.
    for candidate in sorted(cache_root.rglob("*")):
        if not candidate.is_file() or candidate.resolve() != candidate and candidate.is_symlink():
            continue
        if candidate.stat().st_size != entry["bytes"]:
            continue
        if hashlib.sha256(candidate.read_bytes()).hexdigest() == entry["sha256"]:
            return candidate
    return None


def apply(staging, *, replace_existing=False, check_only=False, external_cache=None, require_external=False, base=BASE):
    """Verify overlay sources and stage them into a CurseForge client build.

    Archived entries come from the pinned overlay directory; non-archived
    entries are looked up by size/SHA-256 in ``external_cache`` and reported as
    missing when unavailable. Returns counts plus pending external paths.
    """
    root = staging.resolve(strict=True)
    if not (root / "manifest.json").is_file() or not (root / "overrides").is_dir():
        raise ValueError("Expected a staged CurseForge client build")
    manifest = load_manifest(base)
    files = manifest["files"]
    source_names = manifest.get("sourceNames", {})
    if source_names.keys() - files.keys():
        raise ValueError("Source name override has no overlay destination")
    writes, missing_external, unchanged = [], [], 0
    for release_path, entry in files.items():
        # Destinations must be relative POSIX paths under overrides/.
        if not release_path.startswith("overrides/") or "\\" in release_path or ":" in release_path:
            raise ValueError(f"Invalid overlay destination: {release_path}")
        relative = release_path.removeprefix("overrides/")
        if ".." in relative.split("/") or "" in relative.split("/"):
            raise ValueError(f"Invalid overlay source: {release_path}")
        if entry.get("archived", True):
            source = overlay_source(base, release_path, entry, source_names)
            data = source.read_bytes()
        else:
            # External resource/shader zips are matched in the user-supplied cache.
            source = find_external(external_cache, entry) if external_cache is not None else None
            if source is None:
                missing_external.append(release_path)
                continue
            data = source.read_bytes()
        # Every selected source must match the pinned length and digest exactly.
        digest = hashlib.sha256(data).hexdigest()
        if len(data) != entry["bytes"] or digest != entry["sha256"]:
            raise ValueError(f"Incorrect overlay source: {release_path}")
        dest = checked_file(root, release_path)
        if dest.exists():
            if not dest.is_file() or dest.resolve() != dest:
                raise ValueError(f"Unexpected staged target: {release_path}")
            if hashlib.sha256(dest.read_bytes()).hexdigest() == digest:
                unchanged += 1
                continue
            if not replace_existing:
                raise ValueError(f"Existing staged file differs: {release_path}")
        writes.append((dest, data))
    if require_external and missing_external:
        raise ValueError("Missing external overlay inputs: " + ", ".join(missing_external))
    if not check_only:
        for dest, data in writes:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    return {"written": len(writes), "unchanged": unchanged, "missing_external": missing_external}


def main():
    """Parse CLI arguments, apply the overlay, and print a summary."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staging", type=Path, help="Client build output directory")
    parser.add_argument("--external-cache", type=Path,
                        help="Directory searched recursively for the four pinned external resource zip inputs")
    parser.add_argument("--replace-existing", action="store_true",
                        help="Replace staged files whose bytes differ from the overlay")
    parser.add_argument("--require-external", action="store_true",
                        help="Fail unless all external resource inputs are available")
    parser.add_argument("--check-only", action="store_true",
                        help="Verify sources and staging without writing files")
    args = parser.parse_args()
    try:
        result = apply(args.staging, replace_existing=args.replace_existing, check_only=args.check_only,
                       external_cache=args.external_cache, require_external=args.require_external)
    except ValueError as error:
        parser.error(str(error))
    action = "Would write" if args.check_only else "Wrote"
    print(f"Verified 3.4.1 client overlay. {action} {result['written']} files; "
          f"{result['unchanged']} already identical; {len(result['missing_external'])} external pending")
    for name in result["missing_external"]:
        print("  pending external:", name)


if __name__ == "__main__":
    main()
