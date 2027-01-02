"""Export a local, source-only handoff with checked audit records. No executable payloads or stage samples."""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
from zipfile import ZipFile

from inputs import ROOT, OLD, NEXT, MENU, RETRY, ADDON, BOOT, digest, fresh, pack_jar, require, sha, write_json
from manual import HELPER_JAR
from jadeqa.probe import REPORT as ALPHA_REPORT


def source_files():
    for name in (".gitignore", "README.md", "MAINTENANCE.md", "notes-review.txt", "inputs.lock.json", "inputs.example.json"):
        yield ROOT / name
    for module in ("bootstrap", "bridge_qa", "migration_qa", "client_lab", "compare_jade", "compare_notes", "delta", "frame_qa", "handoff", "inputs", "jade_qa", "legacy", "manual", "manual_qa",
                   "packs", "patches", "release", "verify"):
        yield ROOT / (module + ".py")
    for folder in ("client", "overlays", "qa", "repair", "timeouts", "jadeqa"):
        for path in sorted((ROOT / folder).rglob("*")):
            if path.is_file() and path.suffix in (".py", ".java", ".json", ".txt", ".tsv", ".md"):
                yield path


def client_evidence(name, version, expected):
    runtime = ROOT / "_runtime"
    path = (runtime / name).resolve()
    require(path.parent == runtime, "Use a local test run")
    installed = json.loads((path / "prepared.json").read_bytes())
    report = json.loads((path / "shots/verification.json").read_bytes())
    require(installed["version"] == version and report["version"] == version, "Unexpected version")
    require(all(installed["jars"].get(Path(file).name) == h for file, h in expected.items()),
            "The active candidate does not match the UI test")
    require(report["jars_unchanged"] and report["hidden"] and report["exit"] == 0 and
            report["network"] == report["microphone"] == "denied", "Check offline test status")
    require("PASS " + version in report["frame_log"][-1] and "returnedFrames=60" in report["frame_log"][-1],
            "Run the Options round trip before export")
    shots = {n: digest(path / "shots" / (n + ".png")) for n in ("before", "after", "options", "returned")}
    report.update(checked=expected, screenshot_sha256=shots)
    return (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode()


def export(client, legacy, out, runtime=None, timeouts=None, jade=None, comparison=None, revision=None):
    for path in (client, legacy):
        require(ROOT in path.resolve().parents and (path / "verification.json").is_file(), "Missing QA report")
    meta = json.loads((client / "verification.json").read_bytes())
    require(meta.get("published") is False and meta["target"] == NEXT, "Unexpected candidate")
    require(meta["input_locks"] == digest(ROOT / "inputs.lock.json"), "Stale receipt lock")
    for name, expected in meta["full"].items():
        require(digest(client / "delivery" / name) == expected, "Candidate changed")
    sources = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in source_files()
               if not p.is_symlink() and p.resolve().is_relative_to(ROOT)}
    sources["audit/client.json"] = (client / "verification.json").read_bytes()
    sources["audit/helper.json"] = (legacy / "verification.json").read_bytes()
    sources["audit/changes.txt"] = (client / "notes.txt").read_bytes()
    helper_hash = json.loads(sources["audit/helper.json"])["helper_sha256"]
    require(helper_hash == digest(legacy / HELPER_JAR), "Wrong helper")
    if timeouts:
        path = timeouts.resolve()
        require(ROOT in path.parents and path.is_file(), "Expected a local delay report")
        data = path.read_bytes()
        settings = json.loads(data)
        profile = settings["results"][NEXT]
        require(settings["simulated"] is True and settings["socket_access"] is False
                and profile["package"] == meta["full"]["Motiquies-" + NEXT + "-CurseForge.zip"]
                and profile["bootstrap"] == meta["changed_files"][BOOT], "Wrong timeout report")
        sources["audit/timeouts.json"] = data
    if jade:
        path = jade.resolve()
        require(ROOT in path.parents and path.is_file(), "Expected a local Jade report")
        data = path.read_bytes()
        settings = json.loads(data)
        require(settings["game_started"] is False and settings["simulated_dependencies"] is True
                and settings["callback_result"] == ALPHA_REPORT
                and settings["packages"] == meta["full"]
                and settings["addon"] == meta["changed_files"][ADDON]
                and settings["default_enabled"] is False and settings["packaged_settings"] is False,
                "Wrong Jade report")
        sources["audit/jade-liquid.json"] = data
    if comparison:
        path = comparison.resolve()
        require(ROOT in path.parents and path.is_file(), "Expected a local repack report")
        data = path.read_bytes()
        review = json.loads(data)
        require(review["repack"] == meta["full"] and review["unchanged_mq1"] == meta["unsigned_mq1"]
                and review["unchanged_components"] == meta["changed_files"] and review["crc"] is True
                and review["notes_sha256"] == meta["release_notes_sha256"]
                and review["inventory_sha256"] == digest(client / "inventory.json"),
                "Wrong installation notes comparison report")
        sources["audit/notes-only.json"] = data
    if revision:
        path = revision.resolve()
        require(ROOT in path.parents and path.is_file(), "Expected a local glass gate report")
        data = path.read_bytes()
        review = json.loads(data)
        require(review["revision"] == meta["full"] and review["delta"] == meta["unsigned_mq1"]
                and review["components"] == meta["changed_files"] and review["crc"] is True
                and review["notes_sha256"] == meta["release_notes_sha256"]
                and review["recovery_changes"] == [ADDON] and review["delta_range_checks"] == 8
                and review["unchanged_base"] is True and review["modern_ui_blur_instructions_unchanged"] is True
                and review["inventory_sha256"] == digest(client / "inventory.json"), "Wrong Jade revision report")
        sources["audit/jade-only.json"] = data
    if runtime:
        for name, version, jars in ((runtime[0], OLD, {HELPER_JAR: helper_hash}),
                (runtime[1], NEXT, {k: meta["changed_files"][k] for k in (MENU, RETRY, ADDON, BOOT)})):
            sources["audit/neoforge-" + version + ".json"] = client_evidence(name, version, jars)
    for key, value in sources.items():
        text = value.decode("utf8")
        require(not any(x in text for x in ("C:" + "/Users/", "D:" + "/ProgramData/", "BEGIN " + "PRIVATE KEY")),
                "Check handoff input: " + key)
    hashes = {name: sha(data) for name, data in sorted(sources.items())}
    data = pack_jar(dict(sorted(sources.items())))
    with ZipFile(io.BytesIO(data)) as zip_file:
        require(hashes == {n: sha(zip_file.read(n)) for n in zip_file.namelist()}, "Unexpected source ZIP")
    with fresh(out) as (_, result):
        name = "Motiquies-3.5.2-packaging-and-legacy-check-source.zip"
        (result / name).write_bytes(data)
        (result / (name + ".sha256")).write_bytes((sha(data) + "  " + name + "\n").encode())
        write_json(result / "sources.json", hashes)
    print("Local source-only export", len(hashes), sha(data))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--candidate", type=Path, required=True)
    cli.add_argument("--helper", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--timeouts", type=Path)
    cli.add_argument("--jade", type=Path)
    cli.add_argument("--comparison", type=Path)
    cli.add_argument("--revision", type=Path)
    cli.add_argument("--runtime", nargs=2, metavar=("LEGACY_LAB", "CLIENT_LAB"))
    args = cli.parse_args()
    export(args.candidate, args.helper, args.out, args.runtime, args.timeouts, args.jade, args.comparison, args.revision)
