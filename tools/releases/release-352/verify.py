"""Offline synthetic upgrade and recovery checks. No game, launcher UI or player instance access."""
from __future__ import annotations

import json
import os
import runpy
import shutil
import tempfile
import migration_qa
import tomllib
from pathlib import Path
from zipfile import ZipFile

from inputs import (ADDON, OLD, BASE, NEXT, NEXT_COUNT, CFG, MENU, BOOT, RETRY, PREFIX, ENGINE, CURRENT, LOCK, ROOT,
                    command, digest, normal, portable, pack_jar, require)
from patches import core_table
from packs import SIZES, INSTALL

STATE = ".motiquies-update/"
PREF = "config/motiquies-auto-update.txt"
CORE_CASES = ("chain", "legacy-boot", "switch-off", "manual-hold", "bad-signature", "timeout-350",
              "interrupted-350")
NEXT_CASES = ("clean", "custom-title", "flat-config", "incomplete", "rollback", "retry", "mirror",
              "off", "hold", "offline", "timeout", "badrange", "modified", "extra", "disabled",
              "tampered", "config", "addon-conflict", "addon-preinstalled", "addon-disabled", "addon-renamed",
              *migration_qa.HANDOFF_CASES)
PERSONAL = {
    "options.txt": b"lang:zh_cn\nkey_key.voice_chat:key.keyboard.h\n",
    "config/jei/bookmarks.ini": b"favorite recipes",
    "config/mineastr-client.toml": b"player colours",
    "config/voicechat/voicechat-client.properties": b"microphone_activation_type=VOICE\n",
    "saves/personal/level.dat": b"personal world",
    "screenshots/custom.png": b"personal capture",
    "shaderpacks/custom.zip": b"personal shader", "resourcepacks/skins.zip": b"personal resource pack",
    "servers.dat": b"personal servers", "xaero/map/marker": b"personal waypoint",
    "XaeroWaypoints/local/waypoints.txt": b"other waypoint",
    STATE + "controls-351.tsv": b"custom bindings already reviewed",
    "mods/personal-addon.jar": pack_jar({
        "META-INF/neoforge.mods.toml": b'[[mods]]\nmodId="personal_addon"\nversion="1.0"\n'
    }),
}


def put(root, name, data):
    path = root / name
    require(path.resolve().is_relative_to(root), "Unexpected QA path")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as out:
        out.write(data)


def receipt(root, name):
    path = root / STATE / name
    return path.read_text("utf8").strip() if path.is_file() else None


def unpack_game(paths, pack, root, inventory, previous=None):
    with ZipFile(pack) as z:
        for name in inventory:
            filename = Path(name).name
            if previous and inventory[name] == previous[1].get(name):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                os.link(previous[0] / name, root / name)
            else:
                data = ((paths.extras / filename).read_bytes() if filename in LOCK["external"]
                        else z.read(PREFIX + name))
                put(root, name, data)
                require(digest(root / name) == inventory[name], "Installation mismatch: " + name)


def actual_core(folder, expected):
    found = {}
    for p in (folder / "mods").glob("*.jar"):
        with ZipFile(p) as z:
            if "META-INF/neoforge.mods.toml" not in z.namelist():
                continue
            try:
                text = z.read("META-INF/neoforge.mods.toml").decode("utf-8-sig").replace("\r", "")
                mods = tomllib.loads(text).get("mods", [])
            except (ValueError, UnicodeError):
                continue  # A non-core JAR can use a dialect unsupported by tomllib.
            for mod in mods:
                name = mod.get("modId")
                if name in expected:
                    require(name not in found, "Duplicate core mod: " + name)
                    found[name] = mod["version"]
    require(found == expected, "Installed core IDs and versions differ from confirmation requirements")
    return found


def setup_classes(paths, work, sample):
    src = work / "qa-src"
    src.mkdir()
    for name in ("release-351/qa/ApplyTest.java", "release-351/test/ControlCases.java",
                 "bridge-350/qa/Isolated.java", "bridge-350/qa/BootTest.java"):
        code = paths.source(name)
        if name.endswith("Isolated.java"):
            code = code.replace('if (scenario.equals("live")) return;',
                                'if (scenario.equals("live")) throw new AssertionError("Offline QA only");')
        (src / Path(name).name).write_text(code, "utf8", newline="\n")
    tests = work / "test-classes"
    cp = [sample / n for n in (MENU, BOOT, RETRY)]
    paths.compile([*src.glob("*.java"), *(ROOT / "qa").glob("*.java")], tests, cp)
    result = paths.run_java([tests, sample / MENU], "org.motiquies.menus.ControlCases", [], work)
    require("repeat tests passed" in result, "Controls regression")
    return tests


def cases(paths, workspace, old, base, candidate=None, payloads=None):
    work = workspace / "fixture"
    work.mkdir()
    origin, initial, installed = work / "origin", work / "old", work / "base"
    origin.mkdir()
    for key in (normal(BASE), *LOCK["signed351"]):
        shutil.copyfile(paths.signed351 / key, origin / key)
    shutil.copyfile(paths.engine, origin / ENGINE)
    unpack_game(paths, paths.standard350, initial, old)
    unpack_game(paths, paths.standard351, installed, base, (initial, old))
    core = core_table(paths)
    actual_core(installed, core)
    report = {"controls": "default, held, custom chords and repeated migration passed",
              "core": {"3.5.1": 27}, "signed_350_to_351": {}}
    if candidate:
        import manual
        temporary_helper = manual.helper(paths, work)
        for name, data in payloads.items():
            put(origin, name, data)
        # Trusted Boot never receives the draft as an active plan. Only the unit harness reads it.
        sample = work / "candidate"
        target = {**base, **{k: digest(v) for k, v in candidate.items()}}
        for name in target:
            p = sample / name
            p.parent.mkdir(parents=True, exist_ok=True)
            if name in candidate:
                shutil.copyfile(candidate[name], p)
            else:
                os.link(installed / name, p)
        actual_core(sample, core)
        report["core"][NEXT] = 27
        report["unsigned_transaction_351_to_352"] = {}
    else:
        sample = installed
    tests = setup_classes(paths, work, sample)
    table = work / "core.tsv"
    table.write_bytes("".join(k + "\t" + v + "\n" for k, v in core.items()).encode())
    standalone = {CFG, MENU, BOOT, RETRY, *(candidate or {})}

    def one(label):
        with tempfile.TemporaryDirectory(dir=work, prefix="game-") as instance:
            g = Path(instance)
            historical = label in CORE_CASES or label == "retained-helper"
            source, first, version = ((initial, old, OLD) if historical else (installed, base, BASE))
            starting = first.copy()
            want = (target if candidate else base).copy()
            for name in first:
                path = g / name
                path.parent.mkdir(parents=True, exist_ok=True)
                if name in standalone:
                    shutil.copyfile(source / name, path)
                else:
                    os.link(source / name, path)
            for name, payload in PERSONAL.items():
                put(g, name, payload)
            if label == "retained-helper":
                put(g, "mods/" + manual.HELPER_JAR, temporary_helper)
            put(g, "qa-only", b"mqs-offline-352")
            put(g, CURRENT, (version + "\n").encode())
            put(g, PREF, b"off\n" if label in ("switch-off", "off") else b"on\n")
            if label in ("manual-hold", "hold"):
                put(g, STATE + "hold", b"")
            if label == "legacy-boot":
                shutil.copyfile(installed / BOOT, g / BOOT)
                starting[BOOT] = base[BOOT]
            if label == "newer-bootstrap":
                shutil.copyfile(sample / BOOT, g / BOOT)
                starting[BOOT] = target[BOOT]
            if label == "custom-title":
                (g / CFG).write_bytes(b'{"window_title":"Personal","mod_theme":false}\n')
                starting[CFG] = want[CFG] = digest(g / CFG)
            if label == "flat-config":
                from inputs import sha
                custom = b'{ "window_title":"Motiquies 3.5.1", "mod_theme":true, "offset":-3.0 }\n'
                (g / CFG).write_bytes(custom)
                starting[CFG] = digest(g / CFG)
                want[CFG] = sha(custom.replace(b"3.5.1", b"3.5.2"))
            if label == "config":
                (g / CFG).write_bytes(b'{"window_title":"Motiquies 3.5.1","extra":{"nested":true}}')
                starting[CFG] = digest(g / CFG)
            if label == "modified":
                (g / MENU).write_bytes(b"player edited JAR")
                starting[MENU] = digest(g / MENU)
            if label == "extra":
                put(g, "mods/custom-menus.jar", pack_jar({
                    "META-INF/neoforge.mods.toml": b'[[mods]]\nmodId="motiquies_menus"\nversion="local"\n'
                }))
                starting["mods/custom-menus.jar"] = digest(g / "mods/custom-menus.jar")
            if label == "disabled":
                put(g, MENU + ".disabled", b"player disabled")
            if label == "addon-preinstalled":
                put(g, ADDON, candidate[ADDON].read_bytes())
                starting[ADDON] = digest(g / ADDON)
            if label == "addon-conflict":
                put(g, ADDON, b"personal liquid build")
                starting[ADDON] = digest(g / ADDON)
            if label == "addon-renamed":
                put(g, "mods/local-liquid.jar", candidate[ADDON].read_bytes())
                starting["mods/local-liquid.jar"] = digest(g / "mods/local-liquid.jar")
            if label == "addon-disabled":
                put(g, ADDON + ".disabled", b"player disabled")

            def run(module, clazz, *args):
                text = paths.run_java([tests, g / module], "org.motiquies." + clazz, args, g)
                require(all((g / k).read_bytes() == v for k, v in PERSONAL.items()), f"{label}: player data")
                return text

            def boot(mode):
                return run(BOOT, "update.BootTest", g, origin, mode)

            def ack(mode):
                return run(MENU, "menus.ApplyTest", g, table, mode)

            def probe(mode):
                return run(RETRY, "retry.RetryProbe", mode)

            def validate(inventory, current, pending=None):
                msg = (receipt(g, "events.log") or "")[-500:]
                require(receipt(g, "current") == current and receipt(g, "pending") == pending,
                        f"{label} expected current={current}, pending={pending}, got {msg}")
                extras = {"personal-addon.jar"}
                if label == "retained-helper":
                    require((g / "mods" / manual.HELPER_JAR).read_bytes() == temporary_helper,
                            "Installed recovery helper changed")
                    extras.add(manual.HELPER_JAR)
                actual = {q.relative_to(g).as_posix(): digest(q) for q in (g / "mods").glob("*.jar")
                          if q.name not in extras}
                actual[CFG] = digest(g / CFG)
                mismatch = [n for n in actual.keys() | inventory.keys() if actual.get(n) != inventory.get(n)]
                require(not mismatch, f"{label} installation mismatch: {mismatch}")

            if label in ("off", "hold", "switch-off", "manual-hold"):
                boot("nonet")
                validate(starting, version)
                return "paused; no request attempted"
            if historical:
                if label in ("bad-signature", "timeout-350"):
                    boot("invalid" if label == "bad-signature" else "timeout")
                    validate(starting, OLD)
                    require(receipt(g, "failure.txt") or receipt(g, "events.log"), "No error evidence")
                    return "old release preserved; error recorded"
                boot("ok")
                validate({**base, BOOT: starting[BOOT]}, OLD, BASE)
                if label == "interrupted-350":
                    boot("nonet")
                    validate(starting, OLD)
                    require(receipt(g, "hold") is not None, "3.5.0 not protected")
                    return "restored to 3.5.0 and paused"
                require("confirmed=true" in ack("direct"), "3.5.1 not acknowledged")
                boot("nonet")
                require(receipt(g, "current") == BASE, "3.5.1 not settled")
                ack("direct")
                validate(base, BASE)
                if starting[BOOT] != base[BOOT]:
                    backup = g / STATE / ("updater-before-" + starting[BOOT] + ".jar.bak")
                    require(digest(backup) == starting[BOOT], "Legacy updater not archived")
                if not candidate or label not in ("chain", "retained-helper"):
                    boot("ok")
                    validate(base, BASE)
                    return "3.5.1 confirmed; all 313 JARs match"
            blocked = {"offline", "timeout", "badrange", "modified", "extra", "disabled", "tampered", "config",
                       "addon-conflict", "addon-disabled", "addon-renamed"}
            aliases = {"addon-conflict": "modified", "addon-disabled": "disabled", "addon-renamed": "extra"}
            scenario = aliases.get(label, label if label in blocked | {"mirror"} else "ok")

            def transaction():
                return run(BOOT, "update.OfflineTransaction", g, origin, scenario)

            result = transaction()
            if label in blocked:
                require("blocked " + scenario in result, f"{label} not blocked")
                validate(starting, BASE)
                if scenario == "disabled":
                    name = ADDON if label == "addon-disabled" else MENU
                    require((g / (name + ".disabled")).read_bytes() == b"player disabled",
                            "Disabled mod dropped")
                return "no commit; local files retained"
            staged = {**want, BOOT: digest(g / BOOT)}
            require(staged[BOOT] == (target[BOOT] if label == "newer-bootstrap" else base[BOOT]),
                    "The MQ1 transaction must not replace a running bootstrap")
            validate(staged, BASE, NEXT)
            require("blocked" in run(MENU, "menus.HandoffProbe", "blocked"),
                    "Bootstrap changed with the healthy receipt still missing")
            if label in ("incomplete", "rollback", "retry"):
                if label == "incomplete":
                    require("confirmed=false" in ack("incomplete"), "Incomplete install acknowledged")
                boot("nonet")
                validate(base, BASE)
                require(receipt(g, "hold") is not None and "NO_CONFIRMATION" in receipt(g, "failure.txt"),
                        "Rollback not protected")
                boot("nonet")
                require("rollback visible" in probe("inspect"), "Missing failure/retry state")
                if label != "retry":
                    return "restored; re-entry held; retry available"
                probe("retry")
                require(receipt(g, "hold") is None, "Failed to re-arm on explicit retry")
                validate(base, BASE)
                transaction()
                validate(staged, BASE, NEXT)
            require("27 current / 27 missing / 27 mismatched" in
                    run(MENU, "menus.ReceiptProbe", table), "Incomplete core verification")
            require(receipt(g, "healthy") == NEXT, "Healthy not written")
            require("blocked" in run(MENU, "menus.HandoffProbe", "blocked"),
                    "Bootstrap changed while healthy was written but pending still existed")
            if label == "hold-before-confirm":
                put(g, STATE + "hold", b"")
            if label == "disabled-before-confirm":
                (g / PREF).write_bytes(b"off\n")
            boot("nonet")
            validate(staged, NEXT)
            note = migration_qa.check(g, label, run, boot, validate, staged, want, PREF, STATE, receipt)
            if note:
                return note
            require(receipt(g, "hold") is None and receipt(g, "failure.txt") is None, "Unexpected issue")
            require("retry hidden" in probe("normal"), "Unexpected retry on a healthy install")
            return (("3.5.0 -> 3.5.1 confirmed; " if historical else "")
                    + f"3.5.2 acknowledged; {NEXT_COUNT} JARs match")

    for label in (*CORE_CASES, *(NEXT_CASES if candidate else ())):
        result = one(label)
        field = "signed_350_to_351" if label in CORE_CASES else "unsigned_transaction_351_to_352"
        report[field][label] = result
        print(label, result, flush=True)
    if candidate:
        import bridge_qa
        report["bridge_history"] = bridge_qa.historical(
            paths, work, origin, tests, sample, table, old, base, target)
        from manual_qa import checks
        report["retained_legacy_helper"] = one("retained-helper")
        print("Retained 3.5.0 helper", report["retained_legacy_helper"], flush=True)
        report["superseded_rollback"] = checks(paths, work, tests, origin, initial, sample, NEXT)
    return report


def installer_checks(paths, workspace, standard, portable_archive, expected_version):
    """The freshly rebuilt, locally verified PCL helper runs only in --check-install mode."""
    require(os.name == "nt", "PCL checks require Windows")
    root = workspace / "便携版 每次新建"
    root.mkdir()
    checks = []
    with ZipFile(portable_archive) as archive:
        for name in archive.namelist():
            require((root / name).resolve().is_relative_to(root), "Installer path outside fixture")
        archive.extractall(root)
    standard_hash = digest(standard)
    pack = root / "modpack.zip"
    require(digest(pack) == standard_hash, "Wrong pack inside portable ZIP")
    patch = root / "patch"
    helper = patch / "portable_start.py"
    require("if sys.argv[1:] != ['--check-install']:" in helper.read_text("utf-8-sig"), "No safe CLI")
    # The starter's only invocation in this test validates the complete local archive. No URLs needed.
    command([patch / "runtime/python.exe", "-B", "-X", "utf8", helper, "--check-install"], root, 120)
    require(digest(root / "Plain Craft Launcher 2.exe") ==
            "e78df5bfe1d294b19a7a95fd64c362209da9ce1e87e400fff91dd54b50b7ec9b", "PCL bootstrap")
    receipt_file = patch / ("motiquies-first-install-" + expected_version.replace(".", ""))
    require(receipt_file.read_text("ascii") == standard_hash, "Incorrect installer receipt")
    checks += ["nested pack and launcher verified", "first install uses fixed Motiquies instance name"]
    api = runpy.run_path(str(root / INSTALL))
    require(api["VERSION"] == "Motiquies" and api["PACK"] == standard_hash and
            api["SIZE"] == pack.stat().st_size, "Portable installer metadata")
    inst = root / ".minecraft/versions/Motiquies"

    def offline(dest, urls, size, expected):
        require(dest.name in LOCK["external"], "Unexpected download in offline test")
        require(LOCK["external"][dest.name][2:] == [size, expected], "Author file mismatch")
        require(all(url.startswith("https://") and
                    url.split("/")[2] in {"mediafilez.forgecdn.net", "edge.forgecdn.net", "cdn.modrinth.com"}
                    for url in urls), "Unexpected author origin")
        shutil.copyfile(paths.extras / dest.name, dest)

    def check_recovery(status):
        result = api["recover"](root, offline)
        require(result == status, f"Expected {status}, got {result}")
        checks.append(status)

    def expect_refusal(name):
        try:
            api["recover"](root, offline)
        except RuntimeError:
            require(inst.is_dir() and pack.is_file(), "Touched unrelated game directory")
            checks.append(name)
            return
        raise AssertionError("Expected refusal: " + name)

    inst.mkdir(parents=True)
    receipt_file.rename(patch / "no-owner")
    expect_refusal("unowned game directory preserved")
    (patch / "no-owner").rename(receipt_file)
    for index, name in enumerate(("options.txt", "servers.dat", "xaero", "config/jei/world", STATE + "hold")):
        put(inst, name, b"personal")
        expect_refusal(name + " preserved")
        require((inst / name).read_bytes() == b"personal", "Player data changed")
        (inst / name).rename(root / ("untouched" + str(index)))
    check_recovery("restart")
    require(not inst.exists(), "Expected interrupted empty setup to be retired")
    check_recovery("first")
    with ZipFile(pack) as standard_file:
        for name in standard_file.namelist():
            if name.startswith(PREFIX) and not name.endswith("/"):
                put(inst, name[len(PREFIX):], standard_file.read(name))
    put(inst, "Motiquies.json", b'{"id":"Motiquies","versions":["1.21.1","21.1.248"]}')
    damaged = ADDON if expected_version == NEXT else MENU
    partial = inst / damaged
    wanted = digest(partial)
    partial.write_bytes(b"PK")
    check_recovery("verified")
    require(digest(partial) == wanted, "Partial JAR not repaired")
    expected_count = NEXT_COUNT if expected_version == NEXT else 313
    require(len(list((inst / "mods").glob("*.jar"))) == expected_count, "Installed count drift")
    sizes = json.loads((root / SIZES).read_bytes())
    require(all((inst / "mods" / k).stat().st_size == size for k, size in sizes.items()), "Installed sizes")
    checks += [f"{expected_count} JARs with both local upstream fixtures", "partial JAR restored"]
    check_recovery("installed")
    done = patch / "RC4B-installed"
    done.rename(patch / "done-1")
    check_recovery("consumed")
    done.rename(patch / "done-2")
    put(inst, "saves/myworld/level.dat", b"world")
    partial.write_bytes(b"custom")
    check_recovery("played")
    require(partial.read_bytes() == b"custom" and (inst / "saves/myworld/level.dat").read_bytes() == b"world",
            "Previously played installation modified")
    return checks
