"""Compare a clean rebuild with the released client and a captured production inventory."""

import argparse
import collections
import csv
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from itertools import groupby


def file_sha(path):
    """Return the SHA-256 hex digest of a file using streaming reads."""
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def reuse_shared_client_files(staging, client, server):
    """Copy server files that are byte-identical in the released client into staging.

    Only missing targets under ``config``, ``kubejs``, or ``mods`` are created,
    and only when the client manifest, server inventory, and actual source bytes
    all agree on the SHA-256. Returns nothing; prints per-section copy counts.
    """
    staging = staging.resolve(strict=True)
    client_root = staging / "client" / "overrides"
    server_root = staging / "server"
    if any(root.resolve(strict=True) != root for root in (client_root, server_root)):
        raise ValueError("Expected ordinary build staging directories")
    copied = collections.Counter()
    for name, expected in server.items():
        relative = PurePosixPath(name)
        if (len(relative.parts) < 2 or relative.parts[0] not in {"config", "kubejs", "mods"}
                or ".." in relative.parts or "\\" in name or ":" in name):
            continue
        if client.get("overrides/" + name) != expected:
            continue
        source = client_root / relative
        target = server_root / relative
        if source.resolve() != source or target.resolve() != target:
            raise ValueError(f"Unexpected link in staging path: {name}")
        if target.exists() or not source.is_file():
            continue
        data = source.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as output:
            output.write(data)
        copied[relative.parts[0]] += 1
    print("Reused released client files:", dict(sorted(copied.items())))


def section(side, relative):
    """Group a staged path by its top-level section for the comparison report."""
    parts = relative.split("/")
    if side == "client" and parts[0] == "overrides":
        return parts[1] if len(parts) > 1 else parts[0]
    return parts[0] if len(parts) > 1 else "root"


def main():
    """Compare a staged rebuild against client and server hashes and write a CSV report."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("staging", "server-inventory", "report"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--client-archive", type=Path, help="Official CurseForge client ZIP")
    parser.add_argument("--client-manifest", type=Path, help="Public client manifest JSON (overrides mapping)")
    parser.add_argument("--reuse-shared-client-files", action="store_true",
                        help="copy missing server files only when all three SHA-256 values agree")
    parser.add_argument("--client-external-jar", nargs=2, action="append", default=[],
                        metavar=("FILENAME", "SHA256"), help="include a locked launcher dependency")
    parser.add_argument("--strict-jar-set", action="store_true",
                        help="fail if an expected JAR is missing, changed or unexpected")
    args = parser.parse_args()
    if bool(args.client_archive) == bool(args.client_manifest):
        parser.error("Provide exactly one of --client-archive or --client-manifest")
    if args.client_manifest:
        manifest = json.loads(args.client_manifest.read_text(encoding="utf-8-sig"))
        client = {name: item["sha256"] for name, item in manifest["overrides"].items()}
    else:
        with ZipFile(args.client_archive) as archive:
            client = {
                name: hashlib.sha256(archive.read(name)).hexdigest()
                for name in archive.namelist() if name.startswith("overrides/") and not name.endswith("/")
            }
    for name, digest in args.client_external_jar:
        if not re.fullmatch(r"[a-zA-Z0-9_.+ -]+\.jar", name) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            parser.error("Invalid external client JAR filename or SHA-256")
        relative = "overrides/mods/" + name
        if relative in client:
            parser.error("External client JAR duplicates a release path")
        client[relative] = digest
    recording = json.loads(args.server_inventory.read_text(encoding="utf-8-sig"))
    server = {name: item["sha256"] for name, item in recording["files"].items()}
    if args.reuse_shared_client_files:
        reuse_shared_client_files(args.staging, client, server)
    counts = collections.Counter()
    mismatched_jars = 0
    with args.report.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["side", "group", "relativePath", "outcome", "expectedSHA256", "actualSHA256"])
        for side, baseline in [("client", client), ("server", server)]:
            root = args.staging / side
            for name, expected in sorted(baseline.items()):
                actual_path = root / name
                actual = file_sha(actual_path) if actual_path.is_file() else ""
                outcome = "identical" if actual == expected else ("different" if actual else "missing")
                group = section(side, name)
                counts[(side, group, outcome)] += 1
                if group == "mods" and name.lower().endswith(".jar") and outcome != "identical":
                    mismatched_jars += 1
                writer.writerow([side, group, name, outcome, expected, actual])
            mods_dir = root / "overrides" / "mods" if side == "client" else root / "mods"
            for jar in sorted(mods_dir.iterdir()) if mods_dir.is_dir() else ():
                if not jar.is_file() or jar.suffix.lower() != ".jar":
                    continue
                name = jar.relative_to(root).as_posix()
                if name not in baseline:
                    mismatched_jars += 1
                    counts[(side, "mods", "unexpected")] += 1
                    writer.writerow([side, "mods", name, "unexpected", "", file_sha(jar)])
    for group, rows in groupby(sorted(counts), key=lambda item: item[:2]):
        print(*group, {row[2]: counts[row] for row in rows})
    if args.strict_jar_set and mismatched_jars:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
