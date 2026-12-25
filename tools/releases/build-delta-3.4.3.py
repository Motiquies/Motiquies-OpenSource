"""Build signed RC10 -> 3.4.3 and 3.4.2 -> 3.4.3 deltas plus the 3.4.3 terminal feed."""

import argparse
import base64
import hashlib
import json
import struct
import sys
import time
import zipfile
from pathlib import Path


SOURCES = ("3.4.0-RC10", "3.4.2")
TARGET = "3.4.3"
PACK = "1.21.1/21.1.248"
ENGINE = "f13281c5853b42a5c8666f879b18672959384051d6ce1e813704629c5350b6e8"
UPDATER = "mods/motiquies-updater.jar"
MENU = "mods/motiquies-menus-0.2.11.jar"
RC10_MENU_SHA = "05bbaa40573973c92a6855634b6a00330405180c3b6beca9160a4f82401af967"
EXTERNAL = "mods/DnDesires-1.21.1-2.3a-BETA.jar"
EXTERNAL_SHA = "d3f7f2384e8327c81671f2d48df15a0bba98ef04b727a430079cfc9145a7a379"
MANAGED_IDS = (
    "motiquies_menus", "motiquies_client_migration", "motiquies_frame_pacing",
    "motiquies_meter", "motiquies_dnd", "motiquies_dnd_zh", "motiquies_mobile_lite",
    "immersive_paintings", "karintea", "gammazone", "voicechat", "voicechat_api",
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inventory(archive, overrides=()):
    result = {}
    for member in archive.namelist():
        if not member.startswith("overrides/"):
            continue
        name = member[10:]
        if name == UPDATER:
            continue
        if (name.startswith("mods/") and name.endswith(".jar")) or name.startswith("licenses/"):
            result[name] = sha(archive.read(member))
    for name, data in overrides:
        if data is None:
            result.pop(name, None)
        else:
            result[name] = sha(data)
    result.setdefault(EXTERNAL, EXTERNAL_SHA)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rc10-release", type=Path, required=True)
    parser.add_argument("--rc10-menu", type=Path, required=True)
    parser.add_argument("--release-342", type=Path, required=True)
    parser.add_argument("--target-release", type=Path, required=True)
    parser.add_argument("--operations", type=Path, required=True)
    parser.add_argument("--boot-source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    rc10_menu = args.rc10_menu.read_bytes()
    if sha(rc10_menu) != RC10_MENU_SHA:
        raise ValueError("Unexpected RC10 menu")
    with zipfile.ZipFile(args.rc10_release) as rc10_zip, zipfile.ZipFile(args.release_342) as old_zip, zipfile.ZipFile(args.target_release) as target_zip:
        before = {
            "3.4.0-RC10": inventory(rc10_zip, ((MENU, rc10_menu),)),
            "3.4.2": inventory(old_zip),
        }
        after = inventory(target_zip)
        needed = sorted(
            name for name in after
            if any(state.get(name) != after[name] for state in before.values())
        )
        carrier = out / f"Motiquies-{TARGET}-CurseForge.zip"
        with zipfile.ZipFile(carrier, "w", zipfile.ZIP_DEFLATED) as z:
            for name in needed:
                z.writestr("overrides/" + name, target_zip.read("overrides/" + name))
        ready_size = carrier.stat().st_size
        plans = {}
        issued = int(time.time())
        expires = issued + 88 * 86400
        with zipfile.ZipFile(carrier) as z, carrier.open("rb") as raw:
            for source, base_state in before.items():
                rows = []
                for name in sorted(base_state.keys() | after.keys()):
                    old = base_state.get(name, "-")
                    new = after.get(name, "-")
                    if old == new:
                        continue
                    if new == "-":
                        offset = compressed = size = total = 0
                    else:
                        info = z.getinfo("overrides/" + name)
                        raw.seek(info.header_offset + 26)
                        names, extras = struct.unpack("<HH", raw.read(4))
                        offset = info.header_offset + 30 + names + extras
                        compressed, size, total = info.compress_size, info.file_size, ready_size
                    rows.append(f"{name}\t{old}\t{new}\t{offset}\t{compressed}\t{size}\t{total}")
                if not rows or len(rows) > 128 or sum(int(row.split("\t")[5]) for row in rows) > 180_000_000:
                    raise ValueError(f"{source} exceeds limits")
                index = [f"base\t{name}\t{hexdigest}" for name, hexdigest in sorted(base_state.items()) if name.startswith("mods/")]
                header = f"MQ1\t{source}\t{TARGET}\t{PACK}\t{issued}\t{expires}\t{ENGINE}"
                plan = "\n".join([header, *(f"id\t{i}" for i in MANAGED_IDS), *index, *rows])
                if len(plan.encode()) > 250000:
                    raise ValueError("Manifest length exceeds cap")
                plans[source] = (plan, rows)
                (out / f"{source}.plan").write_bytes(plan.encode("utf-8"))
        terminal = f"MQ1\t{TARGET}\t{TARGET}\t{PACK}\t{issued}\t{expires}\t-"
        (out / f"{TARGET}.plan").write_bytes(terminal.encode("utf-8"))

    sys.path.insert(0, str(args.operations.resolve()))
    from signing import key, public
    signing_key = key()
    if args.boot_source:
        if public(signing_key) not in args.boot_source.read_text(encoding="utf-8"):
            raise ValueError("Signing key is not trusted by the updater")
    for name in (*SOURCES, TARGET):
        body = (out / f"{name}.plan").read_bytes()
        signature = signing_key.sign(body)
        signing_key.public_key().verify(signature, body)
        (out / f"Motiquies-{name}-update.txt").write_bytes(base64.b64encode(signature) + b"\n" + body)
    report = {
        "carrier": carrier.name,
        "carrier_size": ready_size,
        "carrier_sha256": sha(carrier.read_bytes()),
        "needed": needed,
        "plans": {
            source: {"rows": len(rows), "bytes": len((out / f"{source}.plan").read_bytes())}
            for source, (_, rows) in plans.items()
        },
        "issued": issued,
        "expires": expires,
        "feeds": {n: sha((out / f"Motiquies-{n}-update.txt").read_bytes()) for n in (*SOURCES, TARGET)},
    }
    (out / "delta-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
