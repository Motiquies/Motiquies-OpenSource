"""Full historical regression against pinned artifacts and local-only signed envelopes."""
from __future__ import annotations

import re
import shutil
import tempfile
from pathlib import Path
from zipfile import ZipFile

from inputs import (ADDON, BASE, BOOT, CFG, CURRENT, LOCK, MENU, MOD, NEXT, OLD, PREFIX,
                    ROOT, check, digest, members, normal, require, sha)

BRIDGE = "3.4.5"
HELPER = "bridge-350/qa/MenuTest.java"
TABLE = "bridge-350/menus/UpdateConfirmation.java"


def prepare(paths, work, origin, tests, sample):
    from verify import put
    folder = work / "bridge"
    folder.mkdir()
    check(paths.standard343, LOCK["standard343"])
    check(paths.patch344, LOCK["patch344"])
    for name, accepted in LOCK["signed345"].items():
        src = check(paths.signed345 / name, accepted)
        put(origin, name, src.read_bytes())
    for name, (_, _, _, accepted) in LOCK["external"].items():
        if name.startswith("kaleidoscopedoll-"):
            put(origin, name, check(paths.extras / name, accepted).read_bytes())
    with ZipFile(origin / normal(BRIDGE)) as release:
        menu = release.read(PREFIX + MENU)
    require(sha(menu) == "183c5416dbd52eeb0e300bb151f1219873e2d7101b1f4ef6222b6ba280fb03f4",
            "Historical menu mismatch")
    put(folder, "bridge.jar", menu)
    src = folder / "MenuTest.java"
    src.write_text(paths.source(HELPER), "utf8", newline="\n")
    probes = folder / "classes"
    paths.compile([src], probes, [tests, folder / "bridge.jar"])
    core = re.findall(r'Map.entry\("([^"]+)","([^"]+)"\)', paths.source(TABLE))
    require(len(dict(core)) == len(core) == 13, "Wrong 3.4.5 core")
    put(folder, "core.tsv", "".join(k + "\t" + v + "\n" for k, v in core).encode())
    require(digest(sample / BOOT) == LOCK["bootstrap352"], "Wrong test loader")
    return folder


def install(paths, g, version):
    from verify import PERSONAL, PREF, put
    with ZipFile(paths.standard343) as archive:
        for e in members(archive):
            name = e.filename.removeprefix(PREFIX)
            if name.startswith(MOD) and name.endswith(".jar") or name == CFG:
                put(g, name, archive.read(e))
    if version == "3.4.4":
        with ZipFile(paths.patch344) as patch:
            require({e.filename for e in members(patch)} == {PREFIX + MENU, PREFIX + CFG},
                    "Unexpected historical patch paths")
            for key in (MENU, CFG):
                (g / key).write_bytes(patch.read(PREFIX + key))
    for name, (_, _, _, accepted) in LOCK["external"].items():
        if name.startswith("DnDesires-"):
            put(g, MOD + name, check(paths.extras / name, accepted).read_bytes())
    require(digest(g / BOOT) == LOCK["bootstrap343"], "Unexpected 3.4.x updater")
    for key, data in PERSONAL.items():
        put(g, key, data)
    put(g, "qa-only", b"mqs-offline-352")
    put(g, CURRENT, (version + "\n").encode())
    put(g, PREF, b"on\n")


def historical(paths, work, origin, tests, sample, table, old, base, target):
    """A signed bridge, a signed stable transition, then a separate, deliberately unsigned unit test."""
    from verify import PERSONAL, PREF, STATE, put, receipt
    folder = prepare(paths, work, origin, tests, sample)

    def trial(start, use_new_loader):
        with tempfile.TemporaryDirectory(dir=work, prefix="bridge-") as instance:
            g = Path(instance)
            install(paths, g, start)
            d = g / STATE

            def run(jar, main, *args):
                output = paths.run_java([tests, folder / "classes", g / jar], "org.motiquies." + main, args, g)
                require(all((g / key).read_bytes() == data for key, data in PERSONAL.items()),
                        "Historical hop changed personal data")
                require((g / PREF).read_bytes() == b"on\n", "Preference changed")
                return output

            def boot(mode):
                return run(BOOT, "update.BootTest", g, origin, mode)

            def ack():
                return run(MENU, "menus.ApplyTest", g, table, "direct")

            def match(version):
                entries = (origin / ("Motiquies-" + version + "-update.txt")).read_text("utf8").splitlines()[2:]
                for row in [line.split("\t") for line in entries]:
                    if len(row) != 7:
                        continue
                    path = (g / row[0]).resolve()
                    require(path.is_relative_to(g), "Unexpected release path")
                    require((digest(path) if path.is_file() else "-") == row[2], "Bad hop: " + row[0])

            def inventory(expected, boot_hash):
                goal = {**expected, BOOT: boot_hash}
                jars = {p.relative_to(g).as_posix(): digest(p) for p in (g / MOD).glob("*.jar")
                        if p.relative_to(g).as_posix() not in PERSONAL}
                jars[CFG] = digest(g / CFG)
                different = [k for k in goal.keys() | jars.keys() if goal.get(k) != jars.get(k)]
                require(not different, "Different bridge outcome: " + str(different))

            boot("ok")
            require(receipt(g, "pending") == BRIDGE, "Bridge not reached")
            match(start)
            mode = "retry" if start == "3.4.4" else "ok"
            observed = run(MENU, "menus.MenuTest", g, origin, mode, folder / "core.tsv", "direct")
            require("core=true" in observed and "READY" in observed and receipt(g, "healthy") == BRIDGE,
                    "Bridge failed: " + observed[-500:])
            require(digest(g / BOOT) == LOCK["bootstrap"], "Historical bridge handoff did not complete")
            cache = d / ("forward-" + OLD)
            envelope = origin / "Motiquies-3.4.5-update.txt"
            require((cache / "complete.index").read_bytes() == envelope.read_bytes(), "Cache not signed")
            if mode == "retry":
                require("TIMEOUT" in observed, "Missing author timeout")
            current_hash = LOCK["bootstrap"]
            if use_new_loader:
                # Deliberately separate synthetic check. No change to the historical bridge or real user data.
                cache.rename(d / "old-cache-unused")
                shutil.copyfile(sample / BOOT, g / BOOT)
                current_hash = LOCK["bootstrap352"]
                attempt = run(BOOT, "update.BridgeProbe", origin, "stopdoll")
                require("ERROR DOWNLOAD TIMEOUT" in attempt and not (cache / "complete.index").exists(),
                        "Incomplete prefetch accepted")
                good = run(BOOT, "update.BridgeProbe", origin, "ok")
                require("prefetch-status READY" in good, "New loader did not validate the bridge")
                require((cache / "complete.index").read_bytes() == envelope.read_bytes(), "Cache changed")

            used = boot("nonet")
            require("using signed prefetch index" in used and receipt(g, "current") == BRIDGE
                    and receipt(g, "pending") == OLD, "Prepared payload was not reused")
            match(BRIDGE)
            inventory(old, current_hash)
            require("confirmed=true" in ack() and receipt(g, "healthy") == OLD,
                    "3.5.0 rejected the complete core")
            boot("nonet")
            require(receipt(g, "current") == OLD, "3.5.0 not confirmed")
            boot("ok")
            match(OLD)
            inventory(base, current_hash)
            require(receipt(g, "pending") == BASE and "confirmed=true" in ack(), "3.5.1 confirmation")
            boot("nonet")
            require(receipt(g, "current") == BASE and "direct=false" in ack(), "Unexpected old replacement")
            require(digest(g / BOOT) == current_hash, "Older menu downgraded newer loader")

            result = run(BOOT, "update.OfflineTransaction", g, origin, "ok")
            require("MQ1 applied" in result and receipt(g, "pending") == NEXT, "Draft unit test failed")
            inventory(target, current_hash)
            require("27 current" in run(MENU, "menus.ReceiptProbe", table), "3.5.2 core")
            boot("nonet")
            require(receipt(g, "current") == NEXT and receipt(g, "pending") is None,
                    "3.5.2 not confirmed")
            require(("direct=false" if use_new_loader else "direct=true") in ack(), "Wrong worker result")
            inventory(target, LOCK["bootstrap352"])
            require(receipt(g, "hold") is None and receipt(g, "failure.txt") is None, "Unexpected pause")
            return {"signed": [start, BRIDGE, OLD, BASE], "bridge_warm_cache_accepted": True,
                    "simulated_new_loader_for_warm_cache": use_new_loader,
                    "author_timeout_retried": mode == "retry" or use_new_loader,
                    "draft_transaction": NEXT, "bootstrap": LOCK["bootstrap352"],
                    "jar_count": len(target) - 1, "personal_files": len(PERSONAL)}

    result = {}
    for start, new in (("3.4.3", False), ("3.4.4", False), ("3.4.3", True)):
        name = start + ("-new-prefetch" if new else "-stock")
        result[name] = trial(start, new)
        print("Verified historical chain", name, flush=True)
    return result
