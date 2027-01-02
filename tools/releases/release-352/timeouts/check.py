"""Run offline against the pinned releases. No extracted JAR or QA directory is retained."""
from __future__ import annotations

import argparse
import io
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile
from zipfile import ZipFile

FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLDER.parent))
from inputs import Inputs, OLD, BASE, NEXT, LOCK, ROOT, PREFIX, BOOT, MENU, check, require, sha, normal

REVIEW_ZIP = "eb92458b5cbe22c3d1975e850cff94d49b6da56bd73325efddf9bbf92ffd4df3"
PREVIOUS = "e48016f630ebc3e08cc2cd722c80832970963bc2eb565a2b2c20d1e0db8c60e4"
CURRENT = "aa46e8ff685ef8f53f9cb33f9a1ab7a109d85fc1f69089149931ea44408c65d5"


def run(args, where):
    clean = {key: value for key, value in os.environ.items() if key.upper() not in {
        "JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVAC_OPTIONS", "CLASSPATH"}}
    result = sp.run(args, cwd=where, capture_output=True, timeout=45, env=clean, stdin=sp.DEVNULL,
                    creationflags=getattr(sp,"CREATE_NO_WINDOW",0))
    text = result.stdout.decode("utf8", "replace")
    if result.returncode:
        raise RuntimeError(text[-1500:] + result.stderr.decode("utf8", "replace")[-1200:])
    return text


def probe(paths, version, source, expected, work):
    old = version == OLD
    modern = version == NEXT
    where = work / version
    where.mkdir()
    print(version, flush=True)
    with ZipFile(check(source,expected)) as archive:
        boot, menu = (archive.read(PREFIX + name) for name in (BOOT, MENU))
    require(sha(boot)==(PREVIOUS if old else LOCK["bootstrap352"] if modern else CURRENT),"Updater changed")
    with ZipFile(io.BytesIO(menu)) as wrapped:
        require(wrapped.read("motiquies-bootstrap/updater.jar")==boot,"embedded bootstrap mismatch")
        require(not any("BridgeProgress" in k for k in wrapped.namelist()), "Unexpected bridge")
    with ZipFile(io.BytesIO(boot)) as archive:
        require(("org/motiquies/update/Prefetch.class" in archive.namelist()) != old,"Prefetch mismatch")
    jar = where / "updater.jar"
    jar.write_bytes(boot)
    shell = where / "menu.jar"
    shell.write_bytes(menu)
    (where/".timeout-qa").write_text("offline only")
    cp = os.pathsep.join(map(str,(jar,shell)))
    data = run([paths.jdk/"javap","-J-Xmx180m","-classpath",cp,"-p","-c","-constants",
                "org.motiquies.update.Boot","org.motiquies.update.Early","org.motiquies.update.Fetch",
                "org.motiquies.menus.PackUpdate","org.motiquies.menus.UpdaterBootstrapMigration"], where)
    require("Boot.run:" in data and "UpdaterBootstrapMigration" in data and "addShutdownHook" in data,
            "change to bootstrap entry or worker")
    require("long 7l" in data and "long 300l" in data and "completeOnTimeout:" in data and
            "long 90l" in data and "ProcessHandle.onExit:" in data, "notification and exit worker")
    if modern:
        require("long 15000l" in data and "long 180000000000l" in data, "3.5.2 transfer budget")
    else:
        require("long 4000l" in data and (("long 85000000000l" in data) if old else
                ("long 180l" in data and "long 100l" in data and "long 1000000000l" in data)),
                "historical transfer budget")
    calls = re.findall(r"Method download:\(",data)
    require(len(calls)==(2 if old else 1) and ("Prefetch.engine:" in data)!=old, "engine path changed")
    print("  bootstrap", sha(boot), "file seconds", "85" if old else "180/180 bridge" if modern else "100/180 bridge", flush=True)
    classes = where / "classes"
    run([paths.javac,"-J-Xmx192m","--release","21","-proc:none","-encoding","UTF-8",
         "-classpath",cp,"-d",classes,FOLDER/"TimeoutProbe.java"],where)
    result = run([paths.java,"-Xmx160m","-XX:ActiveProcessorCount=2","-Dfile.encoding=UTF-8",
                  "-Xbootclasspath/a:"+str(work/"guard"),"-Djava.security.manager=localqa.LocalOnly",
                  "-cp",str(classes)+os.pathsep+cp,"org.motiquies.update.TimeoutProbe",version],where)
    steps = [line for line in result.splitlines() if line.startswith("CHECK ")]
    require(len(steps)==(4 if old else 6), "missing offline evidence")
    if not old:
        signed = "Motiquies-3.5.1-update.txt"
        doll = next(n for n in LOCK["external"] if n.startswith("kaleidoscopedoll-"))
        for path, digest in [(paths.signed351/signed, LOCK["signed351"][signed]),
                             (paths.extras/doll, LOCK["external"][doll][-1]),
                             (paths.engine, LOCK["engine"])]:
            (where/path.name).write_bytes(check(path,digest).read_bytes())
        run([paths.javac,"-J-Xmx192m","--release","21","-proc:none","-encoding","UTF-8",
            "-classpath",cp,"-d",classes,FOLDER/"SlowLinkProbe.java"],where)
        retries = run([paths.java,"-Xmx160m","-XX:ActiveProcessorCount=2","-Dfile.encoding=UTF-8",
                      "-Xbootclasspath/a:"+str(work/"guard"),"-Djava.security.manager=localqa.LocalOnly",
                      "-cp",str(classes)+os.pathsep+cp,"org.motiquies.update.SlowLinkProbe",version],where)
        extra = [line for line in retries.splitlines() if line.startswith("CHECK simulated delay 20")]
        require(len(extra) == 1, "missing delay cases")
        steps.extend(extra)
    print("\n".join("  "+line for line in steps))
    return {"bootstrap": sha(boot), "checks": steps, "package": expected}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inputs",type=Path)
    cli.add_argument("--candidate",type=Path,default=ROOT/"outputs/candidate-13/delivery"/normal(NEXT))
    cli.add_argument("--report",type=Path,help="Fresh local verification JSON")
    args = cli.parse_args()
    records = {}
    paths = Inputs(args.inputs)
    with tempfile.TemporaryDirectory(dir=ROOT,prefix="_offline-timeouts-") as temp:
        work = Path(temp)
        run([paths.javac,"-J-Xmx128m","--release","21","-proc:none","-encoding","UTF-8",
             "-d",work/"guard",ROOT/"client/guard/LocalOnly.java"],work)
        for version, package, expected in [(OLD,paths.standard350,LOCK["standard350"]),
                (BASE,paths.standard351,LOCK["standard351"]),(NEXT,args.candidate,REVIEW_ZIP)]:
            records[version] = probe(paths,version,package,expected,work)
    if args.report:
        require(ROOT in args.report.resolve().parents and not args.report.exists(), "Use a fresh local report")
        with args.report.open("x",encoding="utf8",newline="\n") as target:
            json.dump({"socket_access": False, "simulated": True, "results": records}, target, indent=2)
            target.write("\n")
    print("PASS: three local packages, network denied")


if __name__ == "__main__":
    main()
