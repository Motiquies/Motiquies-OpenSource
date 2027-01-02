"""Offline differential checks for obsolete rollback retirement. All writes in a disposable fixture."""
from __future__ import annotations

import os
import shutil
import tempfile
import time
import io
from pathlib import Path
from zipfile import ZipFile

import manual
import frame_qa
from inputs import (OLD, BASE, NEXT, CURRENT, ENGINE, LOCK, ROOT, MENU, RETRY, BOOT, MOD, CFG, PREFIX,
                    digest, require, sha)
from verify import PERSONAL, STATE, PREF, put, receipt, actual_core


REFUSALS = {
    "unknown": "BOOTSTRAP", "same-length": "DIGEST", "old-worker": "BOOTSTRAP",
    "mixed": "SIZE", "different": "IO", "new-pending": "PENDING", "new-failure": "FAILURE",
    "new-hold": "UNKNOWN_ROUTE",
}


def historical_fixture(paths, game, current):
    """Read verified archive entries strictly as opaque data. They are never executed or jar-scanned."""
    start, _, _, journal, sizes = next(manual.routes(paths, OLD))
    put(game, STATE + "journal.tsv", journal)
    for row, size in zip(journal.decode().splitlines(), sizes, strict=True):
        path, _, signature = row.split("\t")
        if paths.legacyStage.is_file():
            # Teams can use the original 3.4.0 ZIP without needing any player metadata.
            with ZipFile(paths.legacyStage) as package:
                entries = [e for e in package.infolist() if e.filename == PREFIX + path]
                require(len(entries) == 1 and entries[0].file_size == size, "Historical member drift")
                data = package.read(entries[0])
        else:
            src = paths.legacyStage / path
            require(not src.is_symlink() and src.stat().st_size == size, "Historical sample drift")
            data = src.read_bytes()
        require(len(data) == size and sha(data) == signature, "Historical byte mismatch")
        put(game, STATE + "stage/" + path, data)
    messages = ("received 484738", "MQ1 applied", "confirmed " + start,
                "feed SocketTimeoutException", "received 2489115", "MQ1 applied", "restored")
    events = "".join(f"2026-12-14T17:20:{i:02}Z {line}\n" for i, line in enumerate(messages))
    put(game, STATE + "events.log", events.encode())
    put(game, CURRENT, (current + "\n").encode())
    put(game, STATE + "engine.bin", paths.engine.read_bytes())
    for name in ("hold", "lock", f"saved-{start}/committed"):
        put(game, STATE + name, b"")
    put(game, STATE + f"saved-{start}/healthy", (start + "\n").encode())
    (game / STATE / "backup/mods").mkdir(parents=True)


def check_receipt(module, game, version):
    with ZipFile(module) as jar:
        expected = dict(row.split("\t") for row in jar.read(manual.core_name(version)).decode().splitlines())
        manifest = jar.read(manual.manifest_name(version)).decode().splitlines()
    require(len(expected) == manual.CHECKS[version], "Invalid version table")
    actual_core(game, expected)
    installed = {p.relative_to(game).as_posix() for p in (game / MOD).glob("*.jar")}
    keys = {row.split("\t")[1] for row in manifest if row.startswith("F\t")}
    require(keys == installed and len(keys) == manual.COUNT[version], "Missing managed artifact")


def copied_game(record, game):
    for filename in (*sorted((record / MOD).glob("*.jar")), record / CFG):
        copy = game / filename.relative_to(record)
        copy.parent.mkdir(parents=True, exist_ok=True)
        if filename.name in (Path(MENU).name, Path(RETRY).name, Path(BOOT).name, Path(CFG).name):
            shutil.copyfile(filename, copy)
        else:
            os.link(filename, copy)


def checks(paths, work, tests, origin, initial, sample, version, helper=None):
    require(version in manual.COUNT and (version == OLD) == bool(helper), "Review mode")
    module = helper or sample / RETRY
    check_receipt(module, sample, version)
    pkg = manual.LEGACY if helper else manual.CURRENT
    qa = work / ("manual-tests-" + version)
    src = work / ("manual-src-" + version)
    src.mkdir()
    probe = src / "ManualProbe.java"
    code = (manual.REPAIR / probe.name).read_text("utf-8")
    probe.write_text(code.replace("package " + manual.CURRENT + ";", "package " + pkg + ";"), "utf8", newline="\n")
    sources = [probe, *frame_qa.sources(src, pkg)]
    if helper:
        sources.append(manual.REPAIR / "LegacyClientProbe.java")
    paths.compile(sources, qa, [module])
    report = {}

    def exercise(mode):
        with tempfile.TemporaryDirectory(dir=work, prefix="manual-") as tmp:
            game = Path(tmp)
            native = mode in ("native", "native-351")
            copied_game(initial if native else sample, game)
            if helper:
                shutil.copyfile(helper, game / MOD / manual.HELPER_JAR)
            put(game, "qa-only", b"mqs-offline-352")
            put(game, PREF, b"on\n")
            for key, data in PERSONAL.items():
                put(game, key, data)

            def boot(scenario):
                paths.run_java([tests, game / BOOT], "org.motiquies.update.BootTest", [game, origin, scenario], game)

            def run(probe_mode):
                entry = {"frames": ".FrameProbe", "entry": ".LegacyClientProbe"}.get(probe_mode, ".ManualProbe")
                args = ["non-windows" if mode == "loader-350" else probe_mode]
                return paths.run_java([qa, module, game / MENU], pkg + entry, args, game)

            if native:
                put(game, CURRENT, (OLD + "\n").encode())
                boot("ok")
                require(receipt(game, "pending") == BASE, "Native transition did not start")
                boot("nonet")
                require(receipt(game, "hold") == "", "No native rollback")
                if helper:
                    require("existing target retained" in run("blocked"), "Newer target recovery should remain paused")
                    return "newer 3.5.1 rollback retained in 3.5.0"
                # Model a fresh manual package replacing all the changed files from the official old release.
                inventory = {Path(MENU).name, Path(RETRY).name, Path(BOOT).name}
                for upgraded in sorted((sample / MOD).glob("*.jar")):
                    path = game / MOD / upgraded.name
                    if not path.exists() or path.name in inventory:
                        shutil.copyfile(upgraded, path)
                shutil.copyfile(sample / CFG, game / CFG)
            else:
                historical_fixture(paths, game, manual.HISTORICAL if mode == "thorough" else version)
                boot("nonet")
                require(receipt(game, "hold") == "", "Stock bootstrap ignored historical hold")

            predecessor = None
            if mode.startswith("loader-") or mode == "native-351" or mode in REFUSALS:
                key = "bootstrap350" if mode == "loader-350" else "bootstrap"
                predecessor = LOCK[key]
                with ZipFile(paths.standard350 if key == "bootstrap350" else paths.standard351) as previous:
                    (game / BOOT).write_bytes(previous.read(PREFIX + BOOT))
                require(digest(game / BOOT) == predecessor, "Wrong old loader")
                boot("nonet")
                require(receipt(game, "hold") == "", "Old bootstrap ignored hold")
                require("blocked" in paths.run_java([tests, game / MENU], "org.motiquies.menus.HandoffProbe",
                        ["blocked"], game), "Replaced before proof")
            if mode in REFUSALS:
                before = receipt(game, "current")
                if mode == "unknown":
                    (game / BOOT).write_bytes(b"personal")
                if mode == "same-length":
                    blob = bytearray((game / BOOT).read_bytes())
                    blob[-1] ^= 1
                    (game / BOOT).write_bytes(blob)
                if mode == "mixed":
                    (game / MENU).write_bytes(b"incorrect menu")
                if mode == "old-worker":
                    put(game, STATE + "bootstrap-migration-worker-352.jar", b"unsupported")
                if mode == "new-pending":
                    put(game, STATE + "pending", (NEXT + "\n").encode())
                if mode == "new-failure":
                    put(game, STATE + "failure.txt",
                        b"2026-12-31T10:00:00Z ROLLBACK NO_CONFIRMATION 3.5.1 3.5.2 Rollback\n")
                if mode == "new-hold":
                    (game / STATE / "journal.tsv").write_bytes(b"new or unrecognized transaction\n")
                if mode == "different":
                    (game / RETRY).write_bytes(b"wrong recovery")
                left = digest(game / BOOT)
                reason = run("refuse-" + REFUSALS[mode])
                require("RETAINED" in reason and receipt(game, "current") == before
                        and receipt(game, "hold") == "" and digest(game / BOOT) == left, "Unproven state changed")
                require(all((game / k).read_bytes() == v for k, v in PERSONAL.items()), "Personal file changed")
                return reason.strip()
            before = digest(game / CFG)
            outcome = run("frames" if predecessor else mode)
            if predecessor:
                stop = time.monotonic() + 25
                while digest(game / BOOT) != LOCK["bootstrap352"] and time.monotonic() < stop:
                    time.sleep(.12)
                require(digest(game / BOOT) == LOCK["bootstrap352"], "Handoff not completed: " + outcome)
                backup = game / STATE / ("updater-before-" + predecessor + ".jar.bak")
                require(digest(backup) == predecessor, "Missing predecessor backup")
                record, = (game / STATE).glob("manual-recovery-*/proof.txt")
                require("bootstrap=" + predecessor in record.read_text("utf8"), "Predecessor audit missing")
            lines = [line for line in outcome.splitlines() if line.startswith("RECOVERED " + version)]
            require(len(lines) == 1, "Manual upgrade not recognized")
            report = lines[0] + ("; replaced " + predecessor[:8] if predecessor else "")
            require(receipt(game, "current") == version and receipt(game, "hold") is None, "Incomplete repair")
            require(digest(game / CFG) == before and (game / PREF).read_bytes() == b"on\n", "Preferences changed")
            if not native:
                require(receipt(game, "saved-" + manual.HISTORICAL + "/healthy") == manual.HISTORICAL,
                        "Archived receipt touched")
            if helper:
                boot("ok")
                require(receipt(game, "pending") == BASE and receipt(game, "hold") is None,
                        "Independent 3.5.0 helper prevented signed 3.5.1 update: "
                        + str(receipt(game, "failure.txt")))
                require(digest(game / RETRY) == LOCK["recovery"], "Stock 3.5.1 recovery missing")
                require(digest(game / MOD / manual.HELPER_JAR) == digest(module), "Helper collision")
                report += " + signed 3.5.1 staged"
            else:
                ok = paths.run_java([tests, game / RETRY], "org.motiquies.retry.RetryProbe", ["normal"], game)
                require("retry hidden" in ok, "Obsolete prompt still visible")
            for key, data in PERSONAL.items():
                require((game / key).read_bytes() == data, "Personal file changed: " + key)
            return report

    for mode in ["thorough", "hmcl", "native", "frames"] + (["entry"] if helper else ["loader-351", "loader-350", "native-351", *REFUSALS]):
        report[mode] = exercise(mode)
        print(version, mode, report[mode], flush=True)
    return report
