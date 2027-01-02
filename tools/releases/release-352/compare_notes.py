"""Prove a documentation-only repack against an independently verified 3.5.2 build."""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

from inputs import ROOT, NEXT, ADDON, BOOT, RETRY, MENU, digest, members, normal, once, portable, require, sha, write_json
from packs import DOC, PCL_DOC, NESTED, INSTALL, compare

OLD = {
    normal(NEXT): "4ba7de4ff290827a2fe55c85eeac1c33f22d90e70f9c99f9e96813b7fa613fcc",
    portable(NEXT): "cebf58f792edd4930b32f73bb468b83780cdfa9005b11e0a51a6d9a5afe1f3aa",
}
STATUS = re.compile(r"候选版|已上线|待上线|尚未上线|待验证|待最终验证|尚未发布|未发布|"
                    r"release candidate|not been released|(?<!/)pending|3\.5\.[01](?!\d)", re.IGNORECASE)
SCRIPTS = ("Start-Motiquies.cmd", "patch/portable_start.py", INSTALL)


def checksums(path):
    return {p.relative_to(path).as_posix(): digest(p) for p in sorted(path.rglob("*")) if p.is_file()}


JADE_11 = "c454c2ac4a81b20118e37cf750833867da53bc446fec9492fe0dea0a550eeeca"


def check_package(path, addon_hash=JADE_11):
    require(path.resolve().is_relative_to(ROOT), "Use only local QA trees")
    meta = json.loads((path / "verification.json").read_bytes())
    require(meta["published"] is False and meta["signatures_created"] == 0 and meta["target"] == NEXT,
            "Wrong release metadata")
    for name, checksum in meta["full"].items():
        archive = path / "delivery" / name
        require(digest(archive) == checksum and archive.with_suffix(".sha256").read_bytes() ==
                (checksum + "  " + name + "\n").encode(), "Full archive or sidecar changed")
        with ZipFile(archive) as z:
            members(z)
            require(z.testzip() is None, "ZIP CRC failure")
    with ZipFile(path / "delivery" / portable(NEXT)) as outer, outer.open(NESTED) as inner:
        require(hashlib.file_digest(inner, "sha256").hexdigest() == meta["full"][normal(NEXT)],
                "Nested package does not match the standalone standard package")
    require(meta["unsigned_mq1"] == checksums(path / "unsigned"), "Delta or draft mismatch")
    require(meta["changed_files"] == checksums(path / "changes"), "Patch mismatch")
    require(meta["changed_files"][ADDON] == addon_hash, "Unexpected Jade Liquid")
    return meta


def verify(previous: Path, current: Path):
    before, after = check_package(previous), check_package(current)
    require(before["full"] == OLD and all(before["full"][k] != after["full"][k] for k in OLD),
            "Select the reviewed original package and a separate repack")
    require(digest(previous / "inventory.json") == digest(current / "inventory.json"), "Changed inventory")
    inventory = json.loads((current / "inventory.json").read_bytes())
    require(len([n for n in inventory if n.endswith(".jar")]) == 314, "Unexpected mod count")
    differences = {"full", "release_notes_sha256"}
    require({k for k in before.keys() | after.keys() if before.get(k) != after.get(k)} == differences,
            "Non-documentation report drift")
    src, dst = previous / "delivery", current / "delivery"
    old_zip, new_zip = src / normal(NEXT), dst / normal(NEXT)
    standard_changes = compare(old_zip, new_zip, {DOC})
    portable_changes = compare(src / portable(NEXT), dst / portable(NEXT), {PCL_DOC, NESTED, INSTALL})
    player_notes = (current / "notes.txt").read_text("utf-8").strip()
    require(sha(player_notes.encode()) == after["release_notes_sha256"], "Stale notes")
    with ZipFile(src / portable(NEXT)) as old, ZipFile(dst / portable(NEXT)) as new, ZipFile(new_zip) as z:
        code = old.read(INSTALL).decode()
        code = once(code, before["full"][normal(NEXT)], after["full"][normal(NEXT)])
        code = once(code, f"SIZE=int('{old_zip.stat().st_size}')", f"SIZE=int('{new_zip.stat().st_size}')")
        require(code.encode() == new.read(INSTALL), "Portable script contains more than a size/hash change")
        for name in SCRIPTS:
            text = new.read(name).decode("utf-8-sig")
            if name.endswith(".py"):
                constants = [m.value for m in ast.walk(ast.parse(text)) if isinstance(m, ast.Constant)
                             and isinstance(m.value, str)]
                text = "\n".join(constants)
            require(not STATUS.search(text), "Stale installer text in " + name)
        for archive, filename in [(z, DOC), (new, PCL_DOC)]:
            text = archive.read(filename).decode("utf-8").replace("\r", "")
            require(not STATUS.search(text), "Stale installation notes in " + filename)
            require(player_notes in text and all(after["changed_files"][n] in text for n in (MENU, RETRY, BOOT)),
                    "Wrong or incomplete package notes")
            require(all(s in text for s in ("标准 ZIP", "PCL2", "Windows", "Jade Liquid 默认关闭",
                     "总开关", "服务器配套", "施法修正", "森罗下界", "8 秒", "15 秒", "180 秒", "保留旧实例",
                     "Motiquies 数据迁移", "备用线路", "正常退出")), "Missing user guidance")
    return dict(reference=before["full"], repack=after["full"], inventory_sha256=digest(current / "inventory.json"),
                standard_changes=standard_changes, portable_changes=portable_changes,
                portable_script_changes=["SHA256 for embedded standard ZIP", "SIZE for embedded standard ZIP"],
                checked_installers=list(SCRIPTS), crc=True, installed_jars=314, unchanged_mq1=after["unsigned_mq1"],
                unchanged_components=after["changed_files"], notes_sha256=after["release_notes_sha256"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--previous", type=Path, required=True)
    cli.add_argument("--candidate", type=Path, required=True)
    cli.add_argument("--report", type=Path, required=True)
    args = cli.parse_args()
    require(ROOT in args.report.resolve().parents and not args.report.exists(), "Use a fresh QA report path")
    report = verify(args.previous, args.candidate)
    write_json(args.report, report)
    print("Installation notes, derived size and hash only. All 314 JARs, settings, draft and delta unchanged.")
