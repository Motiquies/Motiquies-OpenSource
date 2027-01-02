"""Construct MQ1 inputs. No signature creation, network access or active update endpoint."""
import hashlib
import io
import struct
import zlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from inputs import (ADDON, OLD, BASE, NEXT, NEXT_COUNT, GAME, LOCK, PREFIX, MOD, MENU, BOOT, CFG, RETRY, members,
                    normal, pack_jar, require, sha)
from packs import validate_manifest
from patches import identity


def inventory(archive, version):
    with ZipFile(archive) as z:
        validate_manifest(z, version)
        hashes = {CFG: sha(z.read(PREFIX + CFG))}
        for entry in members(z):
            if not (entry.filename.startswith(PREFIX + MOD) and entry.filename.endswith(".jar")):
                continue
            with z.open(entry) as item:
                hashes[entry.filename[len(PREFIX):]] = hashlib.file_digest(item, "sha256").hexdigest()
    for filename, (_, _, _, h) in LOCK["external"].items():
        require(MOD + filename not in hashes, "Bundled upstream file")
        hashes[MOD + filename] = h
    expected = {OLD: 311, BASE: 313, NEXT: NEXT_COUNT}
    require(len(hashes) == expected[version] + 1, "Unexpected number of mods")
    if version == NEXT:
        require(hashes[ADDON] == LOCK["jadeliquid"]["sha256"], "Missing approved Jade Liquid")
    expected_boot = {OLD: "bootstrap350", BASE: "bootstrap", NEXT: "bootstrap352"}
    require(hashes[BOOT] == LOCK[expected_boot[version]], "Unexpected bootstrap")
    if version == BASE:
        require(hashes[MENU] == LOCK[Path(MENU).name] and hashes[RETRY] == LOCK["recovery"]
                and hashes[CFG] == LOCK["config351"], "3.5.1 baseline changed")
    return hashes


def header(source, destination, engine):
    return "\t".join(["MQ1", source, destination, GAME, "START", "END", engine])


def ranges(delta):
    result = {}
    with ZipFile(io.BytesIO(delta)) as z:
        for entry in members(z):
            require(entry.filename.startswith(PREFIX) and entry.compress_type == ZIP_DEFLATED, "Bad delta")
            name = entry.filename[len(PREFIX):]
            pos = entry.header_offset
            require(delta[pos:pos + 4] == b"PK\x03\x04", "Not a local ZIP header")
            filename, extra = struct.unpack_from("<HH", delta, pos + 26)
            start = pos + 30 + filename + extra
            length = entry.compress_size
            require(0 < start < 2**31 and 0 < length <= 67108864 and 0 < entry.file_size <= 67108864,
                    "Outside the 3.5.x download limits")
            # Test exactly what the launcher reads from a server's single-range response.
            inflated = zlib.decompress(delta[start:start + length], -15)
            require(inflated == z.read(entry), f"Range did not inflate: {name}")
            result[name] = [sha(inflated), str(start), str(length), str(entry.file_size), str(len(delta))]
    return result


def generate(before, after, changes, source=BASE, target=NEXT):
    """Compare every installed JAR and the sole managed title before producing the plan."""
    diff = {n for n in before.keys() | after.keys() if before.get(n) != after.get(n)}
    # Both approved hops carry the new bootstrap in the menu. Never write it in an MQ1 transaction.
    boot_pairs = {(OLD, BASE): ("bootstrap350", "bootstrap"),
                  (BASE, NEXT): ("bootstrap", "bootstrap352")}
    old, new = boot_pairs[source, target]
    require(before[BOOT] == LOCK[old] and after[BOOT] == LOCK[new] and BOOT not in changes,
            "Updater can only be handed off after the new menu confirms")
    with ZipFile(io.BytesIO(changes[MENU])) as jar:
        require(sha(jar.read("motiquies-bootstrap/updater.jar")) == after[BOOT],
                "Missing updater in the signed menu payload")
    diff.remove(BOOT)
    require(diff == set(changes) and MENU in diff and CFG in diff and BOOT not in diff,
            f"Unexpected managed change: {diff ^ set(changes)}")
    require(len(diff) <= 128 and sum(map(len, changes.values())) <= 180000000, "Exceeded MQ1 budget")
    protected = []
    for name, data in changes.items():
        if name == CFG:
            continue
        require((name.startswith("mods/motiquies-") or name == ADDON) and name.endswith(".jar"),
                f"Unmanaged patch path: {name}")
        mod_id, _ = identity(data)
        require((mod_id.startswith("motiquies_") or name == ADDON and mod_id == "jadeliquid")
                and mod_id not in protected, "Duplicate or unapproved mod ID")
        protected.append(mod_id)
    payload = pack_jar({PREFIX + name: changes[name] for name in sorted(diff)})
    spans = ranges(payload)
    lines = [header(source, target, LOCK["engine"])]
    lines.extend("id\t" + mid for mid in sorted(protected))
    lines.extend("\t".join(["base", name, before[name]]) for name in sorted(before) if name not in (BOOT, CFG))
    for name in sorted(diff):
        require(spans[name][0] == after[name], "Delta did not match the full installer: " + name)
        lines.append("\t".join([name, before.get(name, "-"), *spans[name]]))
    plan = ("\n".join(lines) + "\n").encode()
    require(len(plan) + 128 < 250000, "Feed too large")
    return {normal(target): payload, source + ".unsigned": plan,
            target + ".unsigned": (header(target, target, "-") + "\n").encode()}


def validate_history(paths, baseline):
    start = inventory(paths.standard350, OLD)
    files = (CFG, MENU, MOD + "motiquies-nether-quality-0.1.0.jar", RETRY)
    with ZipFile(paths.standard351) as z:
        changes = {n: z.read(PREFIX + n) for n in files}
    regenerated = generate(start, baseline, changes, OLD, BASE)
    hashes = {name: sha(data) for name, data in regenerated.items()}
    require(hashes == LOCK["unsigned"], "3.5.0 transition did not reproduce")
    for version in (OLD, BASE):
        envelope = paths.signed351 / f"Motiquies-{version}-update.txt"
        # Match original body to the dry run. The real updater checks the original signed envelope in QA.
        first, rows = envelope.read_bytes().split(b"\n", 1)[1].split(b"\n", 1)
        fields = first.split(b"\t")
        fields[4:6] = [b"START", b"END"]
        require(b"\t".join(fields) + b"\n" + rows == regenerated[version + ".unsigned"],
                "Pinned historical release mismatch")
    return start, hashes


def save(dest, generated):
    dest.mkdir()
    for name, data in generated.items():
        (dest / name).write_bytes(data)
    return {name: sha(data) for name, data in generated.items()}
