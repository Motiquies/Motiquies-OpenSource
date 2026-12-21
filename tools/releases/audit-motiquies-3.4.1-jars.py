"""Compare a released client ZIP with a read-only server inventory, without copying server files."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile


# Public repository relative path to component sources. The private mirror uses
# an extra mirror prefix; the public checkout addresses modules/ directly.
UPSTREAM = "modules/"
REVIEWED = {
    "gammazone-1.0.0.jar": (
        "b60b7e8080774a524c3f64ec439783f5e4817a43cce25bfe553e928713a610c8",
        "pinned upstream",
        "https://github.com/zfwear/Gamma-Zone-Minecraft/tree/182a081f26fae080207b0aacf4fe6d0dc18c4ea56df2f998e7d04fb3e7321004",
    ),
    "karintea-1.21.1-1.0.0.jar": (
        "388621308786eaaf9fa9e6236842224997cba668c10408fe0318577fd2b2759f",
        "pinned upstream",
        "https://github.com/Karuha-4B6172/karintea/releases/tag/v1.0.0",
    ),
    "motiquies-teleport-guard-1.0.0.jar": (
        "59ec6015bafb0458cd6ce304ab05e7c500be998d99a1004cd9a705d04c7d599e",
        "rebuilt classes matched", UPSTREAM + "rc3/teleport-guard",
    ),
    "motiquies-jewelry-guide-server-1.0.0.jar": (
        "cabf034d3ed66a2dbdda396c30c0d51645f5f2488271cd361355d153d16e3006",
        "rebuilt classes matched", UPSTREAM + "rc3/jewelry-guide",
    ),
    "motiquies-cart-replant-0.1.0.jar": (
        "82115d3a5fbd683cb05d36996772b372a8c448b985d81aacad50f6876d40114d",
        "deployed jar matches archived build receipt",
        "modules/neoforge-1.21.1/cart-replant",
    ),
    "motiquies-updater.jar": (
        "4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9",
        "published bootstrap recipe and migration source",
        "tools/releases/build-motiquies-3.4.1.py",
    ),
    "mapsyncer-motiquies-hybrid-stage6i-neoforge-1.21.1.jar": (
        "3580c5ec517ca90ccedb59e1d984df3757e76eebe3d06b5d567df7b8202d2748",
        "rebuilt all 339 archive members matched",
        "tools/releases/mapsync-server-directory-scan",
    ),
}


def digest(data):
    """Return the SHA-256 hex digest of in-memory archive bytes."""
    return hashlib.sha256(data).hexdigest()


def comparison(client, server):
    """Describe whether a JAR is shared unchanged, split, or present on one side."""
    if client and server:
        return "shared-identical" if client == server else "separate-builds"
    return "client-only" if client else "server-only"


def main():
    """Join client ZIP and server inventory JAR hashes into a CSV audit report."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("client", "server-inventory", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    production = json.loads(args.server_inventory.read_text(encoding="utf-8-sig"))["files"]
    server = {
        name.removeprefix("mods/"): record["sha256"]
        for name, record in production.items() if name.startswith("mods/") and name.endswith(".jar")
    }
    with ZipFile(args.client) as package:
        client = {
            name.removeprefix("overrides/mods/"): digest(package.read(name))
            for name in package.namelist() if name.startswith("overrides/mods/") and name.endswith(".jar")
        }
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        csv_writer = csv.writer(stream, lineterminator="\n")
        csv_writer.writerow(["file", "clientSHA256", "serverSHA256", "relationship", "verification", "source"])
        for name in sorted(client.keys() | server.keys(), key=str.casefold):
            c, s = client.get(name, ""), server.get(name, "")
            checksum, status, source = REVIEWED.get(name, ("", "", ""))
            # Review metadata is only reported when every present copy matches the reviewed hash.
            if {value for value in (c, s) if value} != {checksum}:
                status, source = "", ""
            csv_writer.writerow([name, c, s, comparison(c, s), status, source])


if __name__ == "__main__":
    main()
