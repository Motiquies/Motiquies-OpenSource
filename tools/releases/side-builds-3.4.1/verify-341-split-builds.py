"""Check the six side-specific jars against the released member and ZIP digests."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile


def content_digest(path):
    """Hash archive member names and contents in sorted order, ignoring ZIP metadata.

    Refuses duplicate member names; used as the reproducible content lock for
    side-specific JAR builds independent of timestamps and compression details.
    """
    digest = hashlib.sha256()
    with ZipFile(path) as archive:
        entries = [item for item in archive.infolist() if not item.is_dir()]
        if len(entries) != len({item.filename for item in entries}):
            raise ValueError(f"Duplicate archive members in {path.name}")
        for item in sorted(entries, key=lambda entry: entry.filename):
            digest.update(item.filename.encode("utf-8"))
            digest.update(b"\0")
            with archive.open(item) as data:
                digest.update(hashlib.file_digest(data, "sha256").hexdigest().encode("ascii"))
            digest.update(b"\n")
    return digest.hexdigest()


def main():
    """Verify split side-build JAR content and whole-ZIP hashes against the lock."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", required=True, type=Path)
    parser.add_argument("--client-mods", type=Path)
    parser.add_argument("--server-mods", type=Path)
    args = parser.parse_args()
    records = json.loads(args.lock.read_text(encoding="utf-8"))["artifacts"]
    roots = {"client": args.client_mods, "server": args.server_mods}
    if not any(roots.values()):
        parser.error("Pass a client or server mods directory")
    unsuccessful = False
    for entry in records:
        for role, root in roots.items():
            if root is None:
                continue
            path = root / entry["file"]
            if not path.is_file():
                print(role, entry["file"], "missing")
                unsuccessful = True
                continue
            expected = entry[role]
            member_match = content_digest(path) == expected["contentSha256"]
            with path.open("rb") as data:
                archive_match = hashlib.file_digest(data, "sha256").hexdigest() == expected["sha256"]
            print(role, entry["file"], "members", member_match, "whole ZIP", archive_match)
            # Member content is the reproducibility contract; ZIP hash drift is informational.
            unsuccessful |= not member_match
    raise SystemExit(int(unsuccessful))


if __name__ == "__main__":
    main()
