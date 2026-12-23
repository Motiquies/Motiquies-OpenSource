"""Build the signed RC10 -> 3.4.2 delta carrier, plan, and terminal 3.4.2 feed."""

import argparse
import base64
import hashlib
import json
import struct
import sys
import time
import zipfile
from pathlib import Path


SOURCE = "3.4.0-RC10"
TARGET = "3.4.2"
PACK = "1.21.1/21.1.248"
ENGINE = "f13281c5853b42a5c8666f879b18672959384051d6ce1e813704629c5350b6e8"
UPDATER = "mods/motiquies-updater.jar"
MENU = "mods/motiquies-menus-0.2.11.jar"
EXTERNAL = "mods/DnDesires-1.21.1-2.3a-BETA.jar"
EXTERNAL_SHA = "d3f7f2384e8327c81671f2d48df15a0bba98ef04b727a430079cfc9145a7a379"
MANAGED_IDS = (
    "motiquies_menus", "motiquies_client_migration", "motiquies_frame_pacing",
    "motiquies_meter", "motiquies_dnd", "motiquies_dnd_zh", "motiquies_mobile_lite",
    "immersive_paintings", "karintea", "gammazone", "voicechat", "voicechat_api",
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inventory(archive, *overrides):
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
    parser.add_argument("--base-release", type=Path, required=True)
    parser.add_argument("--rc10-menu", type=Path, required=True)
    parser.add_argument("--target-release", type=Path, required=True)
    parser.add_argument("--operations", type=Path, required=True)
    parser.add_argument("--boot-source", type=Path, help="updater Boot.java used to confirm the signing key is trusted")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    rc10_menu = args.rc10_menu.read_bytes()
    if sha(rc10_menu) != "05bbaa40573973c92a6855634b6a00330405180c3b6beca9160a4f82401af967":
        raise ValueError("Unexpected RC10 menu")
    with zipfile.ZipFile(args.base_release) as base_zip, zipfile.ZipFile(args.target_release) as target_zip:
        before = inventory(base_zip, (MENU, rc10_menu))
        after = inventory(target_zip)
        carrier = out / f"Motiquies-{TARGET}-CurseForge.zip"
        needed = sorted(name for name in after if before.get(name) != after[name])
        with zipfile.ZipFile(carrier, "w", zipfile.ZIP_DEFLATED) as z:
            for name in needed:
                z.writestr("overrides/" + name, target_zip.read("overrides/" + name))
        ready_size = carrier.stat().st_size
        rows = []
        with zipfile.ZipFile(carrier) as z, carrier.open("rb") as raw:
            for name in sorted(before.keys() | after.keys()):
                old = before.get(name, "-")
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
            raise ValueError("Plan exceeds limits")
        index = [f"base\t{name}\t{digest}" for name, digest in sorted(before.items()) if name.startswith("mods/")]
        issued = int(time.time())
        expires = issued + 88 * 86400
        header = f"MQ1\t{SOURCE}\t{TARGET}\t{PACK}\t{issued}\t{expires}\t{ENGINE}"
        plan = "\n".join([header, *(f"id\t{i}" for i in MANAGED_IDS), *index, *rows])
        if len(plan.encode()) > 250000:
            raise ValueError("Manifest length exceeds legacy updater cap")
        (out / f"{SOURCE}.plan").write_bytes(plan.encode("utf-8"))
    terminal = f"MQ1\t{TARGET}\t{TARGET}\t{PACK}\t{issued}\t{expires}\t-"
    (out / f"{TARGET}.plan").write_bytes(terminal.encode("utf-8"))

    sys.path.insert(0, str(args.operations.resolve()))
    from signing import key, public
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    signing_key = key()
    if args.boot_source:
        boot = args.boot_source.read_text(encoding="utf-8")
        if public(signing_key) not in boot:
            raise ValueError("Signing key is not trusted by the updater")
    for name in (SOURCE, TARGET):
        body = (out / f"{name}.plan").read_bytes()
        sig = signing_key.sign(body)
        signing_key.public_key().verify(sig, body)
        (out / f"Motiquies-{name}-update.txt").write_bytes(base64.b64encode(sig) + b"\n" + body)
    report = {
        "carrier": carrier.name,
        "carrier_size": ready_size,
        "carrier_sha256": sha(carrier.read_bytes()),
        "rows": rows,
        "issued": issued,
        "expires": expires,
        "plan_bytes": len(plan.encode()),
        "base_lines": len(index),
        "feeds": {
            name: sha((out / f"Motiquies-{name}-update.txt").read_bytes())
            for name in (SOURCE, TARGET)
        },
    }
    (out / "delta-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
