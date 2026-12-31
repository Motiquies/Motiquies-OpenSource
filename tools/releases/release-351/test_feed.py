"""Test the signed 3.5.0 -> 3.5.1 path offline on synthetic instances with the shipped JARs."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from zipfile import ZipFile
from compile_release import HERE, CFG, RETRY, LOCK, bridge, checked, digest, require, external
from prepare_feed import SOURCE, VERSION, ARCHIVE, inspect
from package_release import NORMAL

BASE = bridge.BASE_UPDATER
UP = bridge.UP
MENU = bridge.MENU
STATE = ".motiquies-update/"
RETRY_PATH = "mods/" + RETRY
PROOF = {
    "saves/demo/world.dat": b"sample world", "screenshots/share.png": b"personal image",
    "options.txt": b"lang:zh_cn\nkey_key.voice_chat:key.keyboard.h\n",
    "config/jei/bookmarks.ini": b"favorites", "xaero/map/test": b"marker",
    "shaderpacks/demo.zip": b"shader", "resourcepacks/demo.zip": b"demo",
    "config/mineastr-client.toml": b"player colors", "servers.dat": b"personal list",
    "config/voicechat/voicechat-client.properties": b"microphone_activation_type=VOICE\n",
}


def put(root, part, data):
    path = root / part
    require(path.resolve().is_relative_to(root), "Bad path")
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("xb") as out:
        out.write(data)


def read(root, part):
    f = root / STATE / part
    return f.read_text("utf8").strip() if f.exists() else None


def exercise(jdk, standard350, standard351, extras, signed, engine, dest):
    out = external(dest)
    out.mkdir()
    folders = HERE.parent / "bridge-350" / "qa"
    target = inspect(standard351, "standard351")
    start = inspect(standard350, "standard350")
    checked(engine, bridge.ENGINE)
    checked(signed / ARCHIVE, LOCK["unsigned"][ARCHIVE])
    for v in (SOURCE, VERSION):
        raw = (signed / f"Motiquies-{v}-update.txt").read_bytes()
        header, tail = raw.split(b"\n", 1)[1].split(b"\n", 1)
        fields = header.split(b"\t")
        fields[4:6] = [b"START", b"END"]
        require(bridge.sha(b"\t".join(fields) + b"\n" + tail) == LOCK["unsigned"][v + ".unsigned"],
                "Signed plan differs from the pinned unsigned data")

    def tool(args, cwd=out):
        r = subprocess.run(args, cwd=cwd, capture_output=True, timeout=120,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        text = (r.stdout + r.stderr).decode("utf-8", "replace")
        require(r.returncode == 0, text[-900:])
        return text

    with tempfile.TemporaryDirectory(dir=out, prefix="qa351-") as d:
        w = Path(d)
        feed, source, tests = w / "feed", w / "source", w / "qa"
        for directory in (feed, source, tests):
            directory.mkdir()
        for name in (ARCHIVE, "Motiquies-3.5.0-update.txt", "Motiquies-3.5.1-update.txt"):
            shutil.copyfile(signed / name, feed / name)
        shutil.copyfile(engine, feed / engine.name)
        with ZipFile(standard350) as a, ZipFile(standard351) as b:
            for path in start:
                n = Path(path).name
                if n in LOCK["external"]:
                    put(source, path, checked(extras / n, LOCK["external"][n][-1]).read_bytes())
                else:
                    put(source, path, a.read("overrides/" + path))
            for name in (MENU, UP, RETRY_PATH):
                put(w, name, b.read("overrides/" + name))
        core = re.findall(r'Map.entry\("([^"]+)",\s*"([^"]+)"\)',
                          (HERE / "menus" / "UpdateConfirmation.java").read_text("utf8"))
        require(len(core) == 27 and len(dict(core)) == 27, "QA inventory")
        put(w, "core.tsv", "".join(k + "\t" + v + "\n" for k, v in core).encode())
        cp = os.pathsep.join(str(w / n) for n in (UP, MENU))
        tool([jdk / "javac", "-J-Xmx280m", "-encoding", "UTF-8", "-proc:none", "-cp", cp,
              "-d", tests, folders / "BootTest.java", folders / "Isolated.java", HERE / "qa/ApplyTest.java"])
        log = {}

        def one(scenario):
            with tempfile.TemporaryDirectory(dir=w, prefix="game-") as case:
                g = Path(case)
                for n in start:
                    p = g / n
                    p.parent.mkdir(exist_ok=True, parents=True)
                    if n in (MENU, UP, CFG):
                        shutil.copyfile(source / n, p)
                    else:
                        os.link(source / n, p)
                for n, b in PROOF.items():
                    put(g, n, b)
                put(g, "qa-only", b"local")
                put(g, STATE + "current", b"3.5.0\n")
                put(g, "config/motiquies-auto-update.txt", b"off\n" if scenario == "off" else b"on\n")
                old = start.copy()
                want = target.copy()
                if scenario in ("bootstrap", "mirror"):
                    shutil.copyfile(w / UP, g / UP)
                    old[UP] = target[UP]
                if scenario == "helper":
                    shutil.copyfile(w / RETRY_PATH, g / RETRY_PATH)
                    old[RETRY_PATH] = target[RETRY_PATH]
                if scenario == "custom":
                    (g / CFG).write_bytes(b'{"window_title":"Personal","other":5}')
                    old[CFG] = want[CFG] = digest(g / CFG)
                if scenario == "modified":
                    (g / MENU).write_bytes(b"pinned by player")
                    old[MENU] = digest(g / MENU)
                if scenario == "hold":
                    put(g, STATE + "hold", b"")

                def run(mode, boot=True):
                    jcp = os.pathsep.join([str(g / (UP if boot else MENU)), str(tests)])
                    args = (["org.motiquies.update.BootTest", g, feed, mode] if boot else
                            ["org.motiquies.menus.ApplyTest", g, w / "core.tsv", mode])
                    r = tool([jdk / "java", "-Xmx320m", "-XX:ActiveProcessorCount=2",
                              "-Dfile.encoding=UTF-8", "-cp", jcp, *args], g)
                    require(all((g / p).read_bytes() == b for p, b in PROOF.items()), "Personal files")
                    return r

                def verify(inventory, v, pending=None):
                    require(read(g, "current") == v and read(g, "pending") == pending,
                            f"{scenario}: current={read(g,'current')} pending={read(g,'pending')} "
                            + (read(g, "events.log") or "")[-500:])
                    actual = {p.relative_to(g).as_posix(): digest(p) for p in (g / "mods").glob("*.jar")}
                    actual[CFG] = digest(g / CFG)
                    require(actual == inventory, f"{scenario}: file mismatch " +
                            str([n for n in actual.keys() | inventory.keys() if actual.get(n) != inventory.get(n)]))

                errors = ("offline", "timeout", "invalid", "badengine", "badrange", "modified")
                mode = scenario if scenario in errors + ("mirror",) else "ok"
                if scenario in ("off", "hold"):
                    mode = "nonet"
                run(mode)
                if scenario in errors + ("off", "hold"):
                    verify(old, SOURCE)
                    if scenario in errors:
                        require(read(g, "failure.txt") is not None or bool(read(g, "events.log")),
                                "Failure had no record")
                    return "unchanged"
                verify({**want, UP: old[UP]}, SOURCE, VERSION)
                if scenario in ("rollback", "incomplete"):
                    if scenario == "incomplete":
                        require("confirmed=false" in run(scenario, False), "Incomplete accepted")
                    run("nonet")
                    verify(old, SOURCE)
                    require(read(g, "hold") is not None, "No rollback protection")
                    run("nonet")
                    return "restored and held"
                require("confirmed=true" in run("ok", False) and read(g, "healthy") == VERSION,
                        "Confirmation failed")
                run("nonet")
                require(read(g, "current") == VERSION, "Did not settle")
                run("direct" if scenario == "direct" else "ok", False)
                end = time.monotonic() + 25
                while digest(g / UP) != want[UP] and time.monotonic() < end:
                    time.sleep(.15)
                if old[UP] != want[UP]:
                    require(digest(g / STATE / ("updater-before-" + old[UP] + ".jar.bak")) == old[UP],
                            "Legacy bootstrap backup")
                run("ok")
                verify(want, VERSION)
                require(read(g, "failure.txt") is None and read(g, "hold") is None, "Unexpected warning")
                return "confirmed, all 313 JARs match"

        for case in ("clean", "bootstrap", "mirror", "helper", "custom", "direct", "rollback", "incomplete",
                     "off", "hold", "offline", "timeout", "invalid", "badengine", "badrange", "modified"):
            log[case] = one(case)
            print(case, log[case], flush=True)
            (out / "results.json").write_text(json.dumps(log, indent=2) + "\n", "utf8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("jdk", "standard350", "standard351", "extras", "signed", "engine", "dest"):
        p.add_argument(field, type=Path)
    exercise(**{k: v.resolve() for k, v in vars(p.parse_args()).items()})
