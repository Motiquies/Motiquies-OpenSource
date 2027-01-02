"""Motiquies 3.5.2 local-only packaging and verification. Never signs, publishes or contacts a server."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import tempfile

import delta
from inputs import (ADDON, BASE, BOOT, CFG, LOCK, MENU, NEXT, RETRY, ROOT, Inputs, digest, fresh, normal,
                    portable, require, sha, toolchain, write_json)
import packs
import patches
import verify


def overlay_paths(args):
    if args.menu_sources:
        return [p.resolve() for p in args.menu_sources]
    return None  # A supplied binary overrides only its own module's bundled sources.


def notes_from(filename):
    text = filename.read_text("utf-8-sig").strip()
    require(0 < len(text) <= 16384 and all(c in "\n\t" or ord(c) >= 32 for c in text),
            "Expected plain UTF-8 player-facing release notes")
    return text


def baseline(args, paths):
    """Do not create any 3.5.2 artifacts. Only produce a QA report for historical packages."""
    with fresh(args.out) as (work, out):
        paths.verify(old=True, build=True)
        recreated = packs.complete(paths, work / "reproduction")
        previous = delta.inventory(paths.standard351, BASE)
        original, history = delta.validate_history(paths, previous)
        result = {
            "purpose": "3.5.1 byte-identical repack and 3.5.0 -> 3.5.1 historical tests only",
            "published": False, "toolchain": toolchain(), "original_archives": recreated,
            "historical_transition": history,
        }
        result["upgrade_qa"] = verify.cases(paths, work, original, previous)
        result["installation"] = verify.installer_checks(
            paths, work, paths.standard351, paths.portable351, BASE)
        write_json(out / "verification.json", result)
    print("Historical reproduction and checks completed. No installer retained.", flush=True)


def compile_to(paths, work, out, args):
    mods, build = patches.compile_layers(paths, work, args.jars, overlay_paths(args))
    require(BOOT in mods and MENU in mods and RETRY in mods and ADDON in mods and CFG in mods, "Incomplete patch")
    candidate = {}
    for name, data in sorted(mods.items()):
        destination = out / "changes" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        candidate[name] = destination
    return mods, build, candidate


def checked_draft(paths, work, out, args, *, full):
    paths.verify(old=full, build=True)
    mods, build, candidate = compile_to(paths, work, out, args)
    baseline_inventory = delta.inventory(paths.standard351, BASE)
    hashes = {k: sha(v) for k, v in sorted(mods.items())}
    report = {
        "purpose": "3.5.2 offline review candidate only", "published": False, "signatures_created": 0,
        "toolchain": toolchain(), "source": BASE, "target": NEXT,
        "old_version_policy": "Keep existing verified 3.5.0 -> 3.5.1 and its original delta intact",
        "manual_review": ["in-game menu, voice, Jade Liquid, and Android", "authorized signing and route tests"],
        "input_locks": digest(ROOT / "inputs.lock.json"),
        "changed_files": hashes, "build": build,
    }
    if not full:
        write_json(out / "local-build.json", report)
        return report
    notes = (notes_from(args.notes).replace("@MENU_SHA256@", hashes[MENU])
             .replace("@RECOVERY_SHA256@", hashes[RETRY])
             .replace("@BOOT_SHA256@", hashes[BOOT]))
    report["release_notes_sha256"] = sha(notes.encode())
    (out / "notes.txt").write_bytes((notes + "\n").encode("utf8"))
    original, regenerated = delta.validate_history(paths, baseline_inventory)
    report["historical_mq1"] = regenerated
    delivery = out / "delivery"
    built = packs.complete(paths, delivery, mods, notes)
    report["full"] = built
    report["packages"] = packs.verify_packages(paths, delivery, mods, notes, built)
    after = delta.inventory(delivery / normal(NEXT), NEXT)
    require(after == {**baseline_inventory, **hashes}, "Full package does not match reviewed changes")
    write_json(out / "inventory.json", {k: after[k] for k in sorted(after)})
    selected = {n: data for n, data in mods.items() if n != BOOT}
    report["mq1_payloads"] = sorted(selected)
    report["bootstrap_handoff"] = {
        "target": hashes[BOOT], "source_351": baseline_inventory[BOOT],
        "installer": "direct", "automatic": "menu embedded -> confirmed startup -> normal exit",
        "legacy_sdk_reproduction": "3.5.1 byte identical",
        "engine_unchanged": LOCK["engine"], "files_not_in_mq1": [BOOT]
    }
    generated = delta.generate(baseline_inventory, after, selected)
    report["unsigned_mq1"] = delta.save(out / "unsigned", generated)
    report["delta_bytes"] = len(generated[normal(NEXT)])
    for key in (normal(NEXT), BASE + ".unsigned", NEXT + ".unsigned"):
        require((out / "unsigned" / key).read_bytes() == generated[key], "Draft content mismatch")
    report["installation"] = verify.installer_checks(
        paths, work, delivery / normal(NEXT), delivery / portable(NEXT), NEXT)
    report["upgrade_qa"] = verify.cases(paths, work, original, baseline_inventory, candidate, generated)
    write_json(out / "verification.json", report)
    return report


def verify_existing(paths, args):
    """Rebuild into a disposable directory. No candidate JARs or scripts from the output are executed."""
    output = args.out.resolve()
    require(output.is_dir() and ROOT in output.parents, "Expected an existing local candidate")
    with tempfile.TemporaryDirectory(dir=ROOT, prefix="_compare-") as tmp:
        work = Path(tmp)
        regenerated = work / "out"
        regenerated.mkdir()
        checked_draft(paths, work, regenerated, args, full=True)
        for directory in ("delivery", "changes", "unsigned"):
            a = {p.relative_to(regenerated).as_posix(): digest(p)
                 for p in (regenerated / directory).rglob("*") if p.is_file()}
            b = {p.relative_to(output).as_posix(): digest(p)
                 for p in (output / directory).rglob("*") if p.is_file()}
            require(a == b, "Reconstruction differs: " + directory)
        for report in ("notes.txt", "inventory.json", "verification.json"):
            require(digest(regenerated / report) == digest(output / report), f"Different report: {report}")
    print("Reconstruction matched packages, drafts, notes and reports.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("baseline", "stage", "build", "verify"))
    parser.add_argument("--inputs", type=Path, help="Local inputs JSON, defaults to inputs.local.json")
    parser.add_argument("--jars", type=Path, help="Optional reviewed JAR replacements")
    parser.add_argument("--menu-sources", type=Path, action="append",
                        help="Java sources, optionally with client-mixins.json; replaces bundled overlays")
    parser.add_argument("--notes", type=Path, help="UTF-8 notes for both complete packages")
    parser.add_argument("--out", type=Path, required=True, help="Fresh directory under this project")
    args = parser.parse_args()
    if args.action in ("build", "verify") and not args.notes:
        parser.error("Supply --notes for complete packages")
    if args.action == "baseline" and (args.jars or args.menu_sources or args.notes):
        parser.error("No candidate inputs permitted in baseline mode")
    paths = Inputs(args.inputs)
    if args.action == "baseline":
        baseline(args, paths)
    elif args.action == "verify":
        verify_existing(paths, args)
    else:
        with fresh(args.out) as (work, out):
            checked_draft(paths, work, out, args, full=args.action == "build")
        print("Local unsigned candidate only:", args.out.resolve(), flush=True)


if __name__ == "__main__":
    main()
