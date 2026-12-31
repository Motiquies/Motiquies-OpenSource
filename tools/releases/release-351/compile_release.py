"""Offline source build. Needs the existing Java 21 SDK and verified original inputs."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
for name in ["bridge-350", "motion-350", "cookery-quality-350", "retry-350"]:
    sys.path.insert(0, str(HERE.parent / name))
import build_bridge as bridge
from build_motion import compile_files, tool
import build_food as cook
import build as retry

LOCK = json.loads((HERE / "inputs.lock.json").read_bytes())
MENU = Path(bridge.MENU).name
BOOT = Path(bridge.UP).name
FOOD = "motiquies-nether-quality-0.1.0.jar"
RETRY = retry.JAR
VERSION = "3.5.1"
CFG = bridge.CONFIG


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(file):
    with file.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def checked(file, expected):
    require(file.is_file() and digest(file) == expected, f"Unexpected input {file.name}")
    return file


def external(folder):
    folder = folder.resolve()
    require(HERE.parents[2] not in (folder, *folder.parents), "Use a directory outside the checkout")
    require(not folder.exists(), "Choose a fresh output directory")
    folder.parent.mkdir(parents=True, exist_ok=True)
    return folder


def build_food(env, temp, mods):
    """Recompile from the same three production classes. Review against the locked test payload."""
    root = cook.HERE / "src/main"
    locked = json.loads((cook.HERE / "inputs.lock.json").read_bytes())
    jars = [checked(mods / n, want) for n, want in locked["files"].items()]
    jars = [p for p in jars if p.name.startswith("kaleidoscope")]
    require(len(jars) == 2, "Cookery and Nether inputs required")
    patched = dict(env, cp=sorted(env["cp"], key=lambda p: Path(p).name!="neoforge-21.1.248-client.jar"))
    classes = compile_files(patched, (root / "java").rglob("*.java"), temp / "food", jars)
    files = {str(f.relative_to(root / "resources").as_posix()): f.read_bytes().replace(b"\r\n", b"\n")
             for f in (root / "resources").rglob("*") if f.is_file()}
    files.update(classes)
    files["LICENSE"] = (cook.HERE / "LICENSE").read_bytes().replace(b"\r\n", b"\n")
    # This fingerprint binds every byte of code and the reviewed mixin descriptors.
    import io
    reviewed = io.BytesIO()
    with zipfile.ZipFile(reviewed, "w") as z:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name)
            entry.create_system = 0
            z.writestr(entry, data)
    require(bridge.sha(reviewed.getvalue()) == locked["sha256"], "Nether QA payload drift")
    key = "META-INF/neoforge.mods.toml"
    before = b'version="0.1.0-test.1"'
    require(files[key].count(before) == 1, "Unexpected Nether metadata")
    files[key] = files[key].replace(before, b'version="0.1.0"')
    return bridge.jar(dict(sorted(files.items())))


def build_bootstrap(env, temp, mods):
    legacy = checked(mods / BOOT, bridge.BASE_UPDATER)
    files = bridge.unzip(legacy.read_bytes())
    compiled = bridge.compile_java(env, temp, "updater", [], {})
    require(all(a in compiled for a in files if a.endswith(".class")), "Incomplete updater source")
    files.update(compiled)
    mf = "META-INF/MANIFEST.MF"
    files[mf] = files[mf].replace(b"Implementation-Version: 1.0.0", b"Implementation-Version: 1.1.0")
    jar = bridge.jar(files)
    require(bridge.sha(jar) == LOCK["bootstrap"], "Updater differs from the published 3.4.5 bridge")
    return jar


def build_menu(env, temp, mods, boot):
    original = checked(mods / MENU, LOCK["menu350"])
    files = bridge.unzip(original.read_bytes())
    src = temp / "menu-src"
    src.mkdir()
    for p in (HERE / "menus").glob("*.java"):
        text = p.read_text("utf8").replace("@UPDATER_SHA256@", bridge.sha(boot))
        (src / p.name).write_text(text, "utf8", newline="\n")
    compiled = compile_files(env, src.glob("*.java"), temp / "menu", [original])
    worker = "org/motiquies/menus/UpdaterBootstrapMigration.class"
    core = "motiquies-bootstrap/updater.jar"
    require(worker in compiled, "Missing updater worker")
    for path, data in files.items():
        if path.endswith(".class") and b"3.5.0" in data:
            require(path in compiled, "Stale class " + path)
    files.update(compiled)
    files[core] = boot
    files["motiquies-bootstrap/worker.jar"] = bridge.jar({worker: compiled[worker],core: boot})
    tests = compile_files(env, (HERE / "test").glob("*.java"), temp / "tests", [temp / "menu",original])
    require("org/motiquies/menus/ControlCases.class" in tests, "missing tests")
    cmd = [tool(env["jdk"],"java"),"-ea","-cp",os.pathsep.join(map(str,[temp/"menu",temp/"tests"]))]
    subprocess.run([*cmd,"org.motiquies.menus.ControlCases"], check=True)
    return bridge.jar(dict(sorted(files.items())))


def run(jdk, sdk, source350, source343_menu, output):
    output = external(output)
    env = bridge.verify_inputs(dict(jdk=str(jdk),sdk=str(sdk)))
    mod_dir = source350 / "mods"
    with tempfile.TemporaryDirectory(dir=output.parent, prefix="mqs351-") as td:
        temp = Path(td)
        boot = build_bootstrap(env, temp, mod_dir)
        food = build_food(env, temp, mod_dir)
        menu = build_menu(env, temp, mod_dir, boot)
        retry.build(jdk, sdk, source343_menu, temp / "recovery")
        recovery = checked(temp / "recovery" / RETRY, LOCK["recovery"]).read_bytes()
        ready = temp / "built"
        ready.mkdir()
        for name, blob in ((MENU,menu), (FOOD,food), (RETRY,recovery), (BOOT,boot)):
            require(bridge.sha(blob) == LOCK["bootstrap" if name == BOOT else "recovery" if name == RETRY else name], "Output drift: " + name)
            print(bridge.sha(blob),name,flush=True)
            (ready / name).write_bytes(blob)
        ready.rename(output)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("jdk_bin","sdk","overrides350","menu343","output"):
        parser.add_argument(field,type=Path)
    args = parser.parse_args()
    run(args.jdk_bin, args.sdk, args.overrides350, args.menu343, args.output)
