"""Check 3.5.2 build 12 against 11, including both raw incremental range maps and the legacy receipt."""
from __future__ import annotations

import argparse
import json
import zlib
from pathlib import Path
from zipfile import ZipFile

from compare_notes import JADE_11, check_package
from inputs import (ADDON, BASE, BOOT, CFG, LOCK, MENU, NEXT, PREFIX, RETRY, ROOT, Inputs, command, digest,
                    normal, once, portable, require, sha, unpack, write_json)
from packs import DOC, INSTALL, NESTED, PCL_DOC, SIZES, compare

REFERENCE = {
    normal(NEXT): "4aa05b46310087866535dc40b37f253b55a8d517243f3173e44d0e748c3a3abf",
    portable(NEXT): "65adf683d41bf91cc682dd5fa6f1250c62e4c35b194038566eefb65fa40fc3db",
}
GLASS = "com/zfwear/jadeliquid/glass/GlassRenderer"
BLUR = GLASS + "$ModernUiBlur"
RECEIPT = "verification/manual-3.5.2.tsv"


def differences(a, b):
    require(a.keys() == b.keys(), "Added or missing items")
    return {k for k in a if a[k] != b[k]}


def verify_jars(paths: Inputs, previous: Path, current: Path):
    def items(base, jar):
        return unpack((base / "changes" / jar).read_bytes())

    def disassemble(base):
        tool = paths.jdk / ("javap.exe" if paths.javac.suffix == ".exe" else "javap")
        return command([tool, "-J-Xmx80m", "-p", "-c", "-classpath", base / "changes" / ADDON,
                        BLUR.replace("/", ".")], ROOT).replace("\r", "")

    changed = differences(items(previous, ADDON), items(current, ADDON))
    require(changed == {GLASS + ".class", BLUR + ".class"}, "Unexpected Jade Liquid change")
    bytecode = disassemble(previous)
    require(bytecode and bytecode == disassemble(current), "ModernUiBlur bytecode changed")
    old, new = items(previous, RETRY), items(current, RETRY)
    require(differences(old, new) == {RECEIPT}, "Recovery implementation changed")

    def receipt(base):
        path = base / "changes" / ADDON
        return f"F\t{ADDON}\t{path.stat().st_size}\t{digest(path)}"

    require(once(old[RECEIPT].decode(), receipt(previous), receipt(current)).encode() == new[RECEIPT],
            "The receipt must only update the reviewed Jade Liquid line")
    return dict(jade_entries=sorted(changed), modern_ui_blur_bytecode_sha256=sha(bytecode.encode()),
                modern_ui_blur_instructions_unchanged=True, recovery_resource=RECEIPT, recovery_changes=[ADDON])


def check_delta(path: Path):
    root = path / "unsigned"
    raw = (root / normal(NEXT)).read_bytes()
    lines = (root / (BASE + ".unsigned")).read_text("utf8").splitlines()
    names = [CFG, ADDON, MENU, RETRY]
    require(len(lines) > len(names), "Missing unsigned feed")
    expected = {}
    for name, line in zip(names, lines[-len(names):]):
        filename, original, updated, start, size, expanded, total = line.split("\t")
        start, size, expanded, total = map(int, (start, size, expanded, total))
        require(filename == name and total == len(raw) and start > 0 and 0 < size <= total-start,
                "Unexpected MQ1 range")
        payload = (path / "changes" / filename).read_bytes()
        inflater = zlib.decompressobj(-15)
        result = inflater.decompress(raw[start:start+size], len(payload)+1)
        require(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail
                and result == payload and expanded == len(payload) and updated == sha(payload), "MQ1 mismatch")
        expected[name] = original
    return lines[:-len(names)], expected


def verify(paths: Inputs, previous: Path, current: Path):
    before = check_package(previous, JADE_11)
    after = check_package(current, LOCK["jadeliquid"]["sha256"])
    require(before["full"] == REFERENCE and after["input_locks"] == digest(ROOT / "inputs.lock.json"),
            "Wrong reference or stale lock")
    require(differences(before, after) == {"input_locks", "changed_files", "build", "release_notes_sha256",
                                        "full", "unsigned_mq1", "delta_bytes"}, "Unexpected QA report change")
    require(differences(before["build"], after["build"]) == {"overlays"}
            and differences(before["build"]["overlays"], after["build"]["overlays"]) == {ADDON},
            "Unrelated overlay changed")
    require(differences(before["changed_files"], after["changed_files"]) == {ADDON, RETRY},
            "Only Jade Liquid and the reviewed recovery receipt should differ")
    require(differences(before["unsigned_mq1"], after["unsigned_mq1"]) ==
            {BASE + ".unsigned", normal(NEXT)} and check_delta(previous) == check_delta(current),
            "Historical base, preconditions or no-op draft changed")
    a, b = [json.loads((p / "inventory.json").read_bytes()) for p in (previous, current)]
    require(differences(a, b) == {ADDON, RETRY} and sum(n.endswith(".jar") for n in b) == 314,
            "Managed inventory changed")

    def notes(old, new):
        require(once(old.decode(), before["changed_files"][RETRY], after["changed_files"][RETRY]).encode() == new,
                "Instructions changed beyond the recovery hash")

    notes((previous / "notes.txt").read_bytes(), (current / "notes.txt").read_bytes())
    jars = verify_jars(paths, previous, current)
    src, dst = previous / "delivery", current / "delivery"
    old_zip, new_zip = src / normal(NEXT), dst / normal(NEXT)
    standard = compare(old_zip, new_zip, {DOC, PREFIX + ADDON, PREFIX + RETRY})
    portable_changes = compare(src / portable(NEXT), dst / portable(NEXT), {PCL_DOC, NESTED, INSTALL, SIZES})
    with ZipFile(old_zip) as old, ZipFile(new_zip) as new:
        notes(old.read(DOC), new.read(DOC))
        require(all(new.read(PREFIX + name) == (current / "changes" / name).read_bytes()
                    for name in (CFG, ADDON, MENU, RETRY, BOOT)), "Full package payload mismatch")
    with ZipFile(src / portable(NEXT)) as old, ZipFile(dst / portable(NEXT)) as new:
        notes(old.read(PCL_DOC), new.read(PCL_DOC))
        sizes = json.loads(old.read(SIZES))
        for key in (ADDON, RETRY):
            require(sizes[Path(key).name] == (previous / "changes" / key).stat().st_size, "Stale previous size")
            sizes[Path(key).name] = (current / "changes" / key).stat().st_size
        require(json.dumps(sizes, sort_keys=True, ensure_ascii=False).encode() == new.read(SIZES), "PCL size table")
        code = once(old.read(INSTALL).decode(), before["full"][normal(NEXT)], after["full"][normal(NEXT)])
        code = once(code, f"SIZE=int('{old_zip.stat().st_size}')", f"SIZE=int('{new_zip.stat().st_size}')")
        require(code.encode() == new.read(INSTALL), "Unauthorized PCL recovery changes")
    return dict(reference=before["full"], revision=after["full"], inventory_sha256=digest(current / "inventory.json"),
                standard_changes=standard, portable_changes=portable_changes, crc=True,
                delta_range_checks=8, unchanged_base=True, installed_jars=314,
                delta=after["unsigned_mq1"], components=after["changed_files"],
                only_note_change="SHA-256 of recovery JAR", notes_sha256=after["release_notes_sha256"], **jars)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inputs", type=Path)
    cli.add_argument("--previous", type=Path, required=True)
    cli.add_argument("--candidate", type=Path, required=True)
    cli.add_argument("--report", type=Path, required=True)
    args = cli.parse_args()
    require(ROOT in args.report.resolve().parents and not args.report.exists(), "Use a fresh QA report path")
    write_json(args.report, verify(Inputs(args.inputs), args.previous, args.candidate))
    print("Jade glass gate and derived hashes only. Both packages and eight raw MQ1 ranges checked.")
