"""Generate one delta carrier and one update plan per supported release."""

import argparse
import hashlib
import struct
import time
import zipfile
from pathlib import Path


CHANNEL = "3.4.0-RC10"
UPDATER = "mods/motiquies-updater.jar"
MENU = "mods/motiquies-menus-0.2.11.jar"
EXTERNAL = "mods/DnDesires-1.21.1-2.3a-BETA.jar"
RECENT_LICENSES = (
    "licenses/karintea-1.21.1-1.0.0-LICENSE.txt",
    "licenses/gammazone-1.0.0-LICENSE.txt",
)
MANAGED_IDS = (
    "motiquies_menus", "motiquies_client_migration", "motiquies_frame_pacing",
    "motiquies_meter", "motiquies_dnd", "motiquies_dnd_zh", "motiquies_mobile_lite",
    "immersive_paintings", "karintea", "gammazone",
)


def sha(data):
    """Return the SHA-256 hex digest of bytes."""
    return hashlib.sha256(data).hexdigest()


def inventory(archive, external_hash):
    """Map managed override paths in a release archive to their SHA-256 digests.

    Tracks mod JARs (except the updater), recent license files, and the external
    mod JAR whose hash is supplied separately.
    """
    result = {}
    for member in archive.namelist():
        if not member.startswith("overrides/"):
            continue
        name = member[10:]
        if (name.startswith("mods/") and name.endswith(".jar") and name != UPDATER
            or name in RECENT_LICENSES):
            result[name] = sha(archive.read(member))
    result.setdefault(EXTERNAL, external_hash)
    return result


def main():
    """Generate the RC10 delta carrier ZIP and one signed-plan payload per RC3..RC9 base."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("stable", "external", "menu", "engine", "out"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--source", nargs=2, action="append", required=True, metavar=("CHANNEL", "ARCHIVE"))
    args = parser.parse_args()
    sources = dict(args.source)
    if set(sources) != {f"3.4.0-RC{n}" for n in range(3, 10)}:
        raise ValueError("Include every internal release from RC3 through RC9 exactly once")
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    engine_hash = sha(args.engine.read_bytes())
    if args.engine.name != f"Motiquies-engine-{engine_hash}.bin":
        raise ValueError("Unexpected update engine digest")
    external_hash = sha(args.external.read_bytes())
    new_menu = args.menu.read_bytes()
    with zipfile.ZipFile(args.stable) as target:
        after = inventory(target, external_hash)
        after[MENU] = sha(new_menu)
        before = {}
        for version, source in sources.items():
            with zipfile.ZipFile(source) as original:
                before[version] = inventory(original, external_hash)
        # Carrier includes every changed file for any supported base, written in sorted order.
        needed = {name for name in after if any(state.get(name) != after[name] for state in before.values())}
        destination = out / f"Motiquies-{CHANNEL}-CurseForge.zip"
        with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as z:
            for name in sorted(needed):
                arc = "overrides/" + name
                data = new_menu if name == MENU else target.read(arc)
                z.writestr(arc, data)
    issued = int(time.time())
    expires = issued + 88 * 86400
    with zipfile.ZipFile(destination) as z, destination.open("rb") as raw:
        ready_size = destination.stat().st_size
        for source, base in sorted(before.items()):
            rows = []
            # Each row records old/new hashes and the carrier byte range for the new file.
            for name in sorted(base.keys() | after.keys()):
                old = base.get(name, "-")
                new = after.get(name, "-")
                if old == new:
                    continue
                if new == "-":
                    offset = compressed = size = total = 0
                else:
                    # Parse the local ZIP header to find where the file's compressed data begins.
                    info = z.getinfo("overrides/" + name)
                    raw.seek(info.header_offset + 26)
                    names, extras = struct.unpack("<HH", raw.read(4))
                    offset = info.header_offset + 30 + names + extras
                    compressed, size, total = info.compress_size, info.file_size, ready_size
                rows.append(f"{name}\t{old}\t{new}\t{offset}\t{compressed}\t{size}\t{total}")
            # Enforce the legacy updater's row, size, and manifest length limits.
            if not rows or len(rows) > 128 or sum(int(row.split("\t")[5]) for row in rows) > 180_000_000:
                raise ValueError(f"{source} exceeds the legacy updater plan limits")
            index = [f"base\t{name}\t{digest}" for name, digest in sorted(base.items()) if name.startswith("mods/")]
            header = f"MQ1\t{source}\t{CHANNEL}\t1.21.1/21.1.248\t{issued}\t{expires}\t{engine_hash}"
            plan = "\n".join([header, *(f"id\t{i}" for i in MANAGED_IDS), *index, *rows])
            if len(plan.encode()) > 250000:
                raise ValueError(f"{source} manifest length exceeds the limit")
            (out / f"{source}.plan").write_bytes(plan.encode("utf-8"))
            print(source, len(rows), sum(int(row.split("\t")[4]) for row in rows), "compressed bytes", flush=True)
    terminal = f"MQ1\t{CHANNEL}\t{CHANNEL}\t1.21.1/21.1.248\t{issued}\t{expires}\t-"
    (out / f"{CHANNEL}.plan").write_bytes(terminal.encode("utf-8"))


if __name__ == "__main__":
    main()
