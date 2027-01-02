"""Real NeoForge, hidden isolated title screen, no real login, network, recording input or world."""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import re
import shutil
import subprocess as sp
import uuid
from pathlib import Path
from zipfile import ZipFile

import manual
import manual_qa
from inputs import (ROOT, OLD, BASE, NEXT, LOCK, RETRY, PREFIX, MOD, MENU, CFG, BOOT, VOICE, NEXT_COUNT,
                    Inputs, check, digest, members, pack_jar, require, sha, write_json)
from verify import STATE, PREF

HERE = ROOT / "client"
OUT = ROOT / "_runtime"
INPUTS = json.loads((HERE / "fixture-inputs.json").read_bytes())
HELPER = "5f1921125c0698b2daa459c5da360ac5a45992e2304f78330745d9f6d088f36b"
USER = "OfflineReceipt"
JVM_RAM = 4096


def write(path, text):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def launch_file(old, game):
    # Reuse only the offline lab's known JVM recipe and the read-only libraries and assets referenced in it.
    recipe = check(old / "launch.txt", INPUTS["launch.txt"]).read_text("utf8")
    lines = [s.strip('"') for s in recipe.replace(old.as_posix(), game.as_posix()).splitlines()]
    require(lines[lines.index("--accessToken")+1] == "0", "Not the expected lab")
    require(all(not s.lower().startswith(("--server", "--quickplay", "-javaagent", "-agentlib", "-agentpath"))
                and ".motiquies-update" not in s and "/mods/" not in s.replace("/cpw/mods/", "/")
                for s in lines), "Invalid launch arguments")
    require(Path(lines[lines.index("--gameDir")+1]).resolve() == game, "Game isolation")
    libs = Path(next(s.partition("=")[2] for s in lines if s.startswith("-DlibraryDirectory="))).resolve()
    require(libs.name == "libraries" and Path(lines[lines.index("--assetsDir")+1]).resolve() == libs.parent/"assets",
            "Unexpected asset source")
    copied = 0
    for argument in ("-cp", "-p"):
        i = lines.index(argument)+1
        classpath = []
        for file in lines[i].split(os.pathsep):
            p = Path(file).resolve()
            require(p.is_file() and p.suffix == ".jar", "Expected Java runtime library")
            if not p.is_relative_to(libs):
                require(p.parent.parent == libs.parent/"versions" and p.name == p.parent.name + ".jar",
                        "Non-library material rejected")
                cp = game.parent/"runtime"/p.name
                shutil.copyfile(p, cp)
                require(digest(cp) == digest(p), "Vanilla copy changed")
                p = cp
                copied += 1
            classpath.append(p.as_posix())
        lines[i] = os.pathsep.join(classpath)
    require(copied == 1, "Missing client runtime")
    lines[lines.index("-Xmx4800M")] = f"-Xmx{JVM_RAM}M"
    for key, value in (("--width","1120"), ("--height","720"), ("--accessToken","0"), ("--clientId","0"),
                       ("--xuid","0"), ("--username",USER), ("--uuid",uuid.uuid4().hex)):
        lines[lines.index(key)+1] = value
    write(game / "launch.txt", "".join('"' + line + '"\n' for line in lines))


def offline_install(paths, home, version, candidate, helper):
    game = home / "game"
    package = paths.standard350 if version == OLD else paths.standard351
    check(package, LOCK["standard350" if version == OLD else "standard351"])
    with ZipFile(package) as archive:
        for entry in members(archive):
            if entry.is_dir() or not entry.filename.startswith(PREFIX):
                continue
            key = entry.filename[len(PREFIX):]
            if key in ("servers.dat","servers.dat_old") or key.startswith(("saves/", STATE)):
                continue
            dest = game / key
            require(dest.resolve().is_relative_to(game), "Bad instance path")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as src, dest.open("xb") as out:
                shutil.copyfileobj(src, out, 256*1024)
    for name, (_,_,size,checksum) in LOCK["external"].items():
        src = check(paths.extras / name, checksum)
        require(src.stat().st_size == size and not (game/MOD/name).exists(), "Bad external dependency")
        shutil.copyfile(src, game/MOD/name)
    check(game / VOICE, LOCK["voice"])
    if version == NEXT:
        source = ROOT / candidate
        require(source.resolve().is_relative_to(ROOT), "Use a local rebuilt layer")
        record = source / "local-build.json"
        if not record.exists():
            record = source / "verification.json"
        meta = json.loads(record.read_bytes())
        require(meta["published"] is False and meta["target"] == NEXT, "Local test layer only")
        for key, sha256 in meta["changed_files"].items():
            require(key in (MENU, RETRY, BOOT, CFG, "mods/jadeliquid-0.1.0-mqs352.jar"), "Unknown component")
            src = check(source/"changes"/key, sha256)
            shutil.copyfile(src, game/key)
        module = game / RETRY
    else:
        module = ROOT / helper / manual.HELPER_JAR
        require(module.resolve().is_relative_to(ROOT), "Use own helper")
        check(module, HELPER)
    manual_qa.check_receipt(module, game, version)
    require(len(list((game/MOD).glob("*.jar"))) == manual.COUNT[version], "Wrong number of installed mods")
    if version == OLD:
        shutil.copyfile(module, game/MOD/manual.HELPER_JAR)
    with ZipFile(module) as file:
        (game / ".expected-core.tsv").write_bytes(file.read(manual.core_name(version)))
    manual_qa.historical_fixture(paths, game, manual.HISTORICAL)
    return {p.name:digest(p) for p in sorted((game/MOD).glob("*.jar"))}


def setup_local(paths, home, version):
    game = home/"game"
    old = paths.extras.parent
    require((old/"mq-retry-fixture").read_bytes() == b"fixture only", "Not an approved offline fixture")
    for key, checksum in INPUTS.items():
        if key == "launch.txt": continue
        dest = game / key
        dest.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(check(old/key, checksum), dest)
    opt = game/"options.txt"
    text = opt.read_text("utf8")
    for key, value in dict(maxFps=30, guiScale=2, fullscreen="false", enableVsync="false", pauseOnLostFocus="false",
                           lang="zh_cn", soundCategory_master="0.0", skipMultiplayerWarning="true").items():
        text, replacements = re.subn("^"+key+":.*$",key+":"+str(value),text,flags=re.M)
        require(replacements == 1, "Malformed offline options")
    write(opt, text)
    write(game / PREF, "on\n")
    write(game/"config/motiquies-nostalgia-v51.checked", "offline\n")
    write(game/".offline-ui-lab","offline\n")
    write(game/".recovery-test-target", version+"\n")
    launch_file(old, game)


def test_layer(paths, home):
    game = home/"game"
    paths.sdk_files = [check(paths.sdk/name, digest_) for name, digest_ in LOCK["sdk"].items()]
    paths.compile(list((HERE/"guard").rglob("*.java")), home/"guard", [])
    classes = paths.compile([*(HERE/"fixture").glob("*.java"), HERE/"RecoveryLab.java"],
                            home/"classes", [game/VOICE], sdk=True)
    layer = {
        "META-INF/neoforge.mods.toml": b'modLoader="javafml"\nloaderVersion="[4,)"\nlicense="MIT"\n[[mods]]\nmodId="mq352_recovery_fixture"\nversion="0.0.1"\ndisplayName="Offline Recovery Audit"\n[[mixins]]\nconfig="mq352-recovery-test.mixins.json"\n',
        "mq352-recovery-test.mixins.json": json.dumps(dict(required=True, minVersion="0.8", compatibilityLevel="JAVA_21",
            package="lab352.mixin", client=["HiddenWindow","NoDiscovery","NoPing","NoMicrophone"],
            injectors={"defaultRequire":1})).encode(), **classes
    }
    jar = game/MOD/"mq352-recovery-offline-only.jar"
    jar.write_bytes(pack_jar(layer))
    return jar


def checks(home):
    game = home/"game"
    flags={"config/fml.toml":["earlyWindowControl = false","versionCheck = false"],
           "config/mineastr-common.toml":["enabled=false"],
           "config/voicechat/voicechat-client.properties":[
               "disabled=true", "muted=true", "onboarding_finished=true", "microphone_activation_type=PTT"],
           "options.txt":["fullscreen:false","soundCategory_master:0.0"],
           ".offline-ui-lab":["offline"]}
    for filename, expected in flags.items():
        text = (game/filename).read_text("utf8")
        require(all(v in text for v in expected), "Missing isolation flags")
    require((game/PREF).read_bytes()==b"on\n" and (game/STATE/"hold").read_bytes()==b"", "Invalid pause state")
    require(not (game/"servers.dat").exists() and not (game/"saves").exists(), "Unexpected user data")
    require(not (home/"game.log").exists(), "Never relaunch this temporary fixture")
    meta = json.loads((home/"prepared.json").read_bytes())
    require({p.name for p in (game/MOD).glob("*.jar")} == set(meta["jars"]), "Unreviewed mod")
    for name,digest_ in meta["jars"].items(): check(game/MOD/name,digest_)
    for name,digest_ in meta["guard"].items(): check(home/name,digest_)
    check(game/"launch.txt",meta["args"])
    return meta


def prepare(paths, home, args):
    require(not home.exists(), "Choose an unused test name")
    home.mkdir(parents=True)
    for folder in ("game","home","shots","runtime","tmp","home/Local","home/Roaming"):
        (home/folder).mkdir()
    check(paths.engine, LOCK["engine"])
    jars = offline_install(paths, home, args.version, args.candidate, args.helper)
    setup_local(paths, home, args.version)
    fixture = test_layer(paths, home)
    jars[fixture.name] = digest(fixture)
    write_json(home/"prepared.json",dict(version=args.version,jars=jars,args=digest(home/"game/launch.txt"),
        guard={p.relative_to(home).as_posix():digest(p) for p in (home/"guard").rglob("*.class")}))
    checks(home)
    print("Prepared",home.name, args.version,len(jars),"offline. No game started.",flush=True)


def run(paths, home):
    meta = checks(home)
    game = home/"game"
    props=["-Xbootclasspath/a:"+(home/"guard").as_posix(), "-Djava.security.manager=localqa.LocalOnly",
           "-Djava.protocol.handler.pkgs=localqa","-Djava.io.tmpdir="+(home/"tmp").as_posix(),
           "-Duser.home="+(home/"home").as_posix(),"-Dhttps.proxyHost=127.0.0.1","-Dhttps.proxyPort=1",
           "-Dhttp.proxyHost=127.0.0.1","-Dhttp.proxyPort=1","-Dmotiquies.menus.reducedMotion=true"]
    mem=(ctypes.c_uint64*8)()
    mem[0]=64
    require(ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)), "Memory status")
    print("Free physical RAM MiB",mem[2]//1048576,flush=True)
    require(mem[2] > 6144*1048576, "Insufficient RAM")
    env={key:value for key,value in os.environ.items() if key.upper() in {
        "SYSTEMROOT","WINDIR","PATH","PROCESSOR_ARCHITECTURE","NUMBER_OF_PROCESSORS","PROGRAMFILES",
        "COMMONPROGRAMFILES","PROGRAMFILES(X86)","COMMONPROGRAMFILES(X86)","SYSTEMDRIVE","JAVA_HOME",
        "PATHEXT","COMSPEC"}}
    env.update(ALSOFT_DRIVERS="null",TMP=str(home/"tmp"),TEMP=str(home/"tmp"),USERPROFILE=str(home/"home"),
               APPDATA=str(home/"home/Roaming"),LOCALAPPDATA=str(home/"home/Local"),USERNAME=USER)
    with (home/"game.log").open("xb") as log:
        proc=sp.Popen([paths.java,*props,"@launch.txt"],cwd=game,env=env,stdin=sp.DEVNULL,
                      stdout=log,stderr=sp.STDOUT, creationflags=sp.CREATE_NO_WINDOW|sp.IDLE_PRIORITY_CLASS)
        print("Hidden local client PID",proc.pid,flush=True)
        try:
            code=proc.wait(timeout=660)
        except sp.TimeoutExpired:
            proc.terminate()
            proc.wait()
            raise
    print("Exit code",code,flush=True)
    trace=(home/"shots/audit.log").read_text("utf8")
    print(trace[-560:])
    require(code == 0 and "PASS " + meta["version"] in trace, "Real recovery did not pass")
    state = game/STATE
    require((game/PREF).read_text().strip()=="on", "Preference changed")
    require((state/"current").read_text().strip()==meta["version"] and not (state/"hold").exists(), "Incomplete")
    require(not any((state/name).exists() for name in ("committed","healthy","failure.txt","pending","retry-paused.txt")),
            "Unexpected update transaction")
    archives = list(state.glob("manual-recovery-*"))
    require(len(archives)==1 and (archives[0]/"hold").is_file(), "Missing audit")
    check(archives[0]/"journal.tsv",manual.JOURNAL)
    require((state/"saved-3.4.0-RC6/healthy").read_bytes()==b"3.4.0-RC6\n","Historic receipt changed")
    require(all(digest(game/MOD/n)==h for n,h in meta["jars"].items()),"Installed jar changed")
    proof = (archives[0]/"proof.txt").read_text().strip()
    write_json(home/"shots/verification.json",dict(version=meta["version"],frame_log=trace.splitlines(),
        receipt=proof,core=manual.CHECKS[meta["version"]],managed=manual.COUNT[meta["version"]],
        jars_unchanged=True,network="denied",microphone="denied",hidden=True,exit=code))
    print("Real offline recovery verified",proof,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("prepare","run"))
    parser.add_argument("name")
    parser.add_argument("--version",choices=(OLD,NEXT))
    parser.add_argument("--inputs",type=Path)
    parser.add_argument("--candidate",default="outputs/candidate-12")
    parser.add_argument("--helper",default="outputs/legacy-12")
    args=parser.parse_args()
    require(re.fullmatch(r"(?:350|352)-[a-z0-9]+",args.name),"Only isolated lab names")
    home=(OUT/args.name).resolve()
    require(home.parent==OUT and OUT.resolve().is_relative_to(ROOT),"Test directory")
    paths=Inputs(args.inputs)
    if args.action=="prepare":
        require(args.version and args.name.startswith(args.version.replace(".","")),"Version selection")
        prepare(paths,home,args)
    else:
        run(paths,home)


if __name__=="__main__":
    main()
