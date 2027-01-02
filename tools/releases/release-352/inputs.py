"""Read-only official inputs. All transient files and outputs live in this checkout."""
from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import zlib
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
LOCK = json.loads((ROOT / "inputs.lock.json").read_bytes())
GAME = LOCK["game"]
OLD = "3.5.0"
BASE = "3.5.1"
NEXT = "3.5.2"
NAME = "Motiquies"
CURRENT = ".motiquies-update/current"
CFG = "kubejs/config/client.json"
MOD = "mods/"
PREFIX = "overrides/"
MENU = MOD + "motiquies-menus-0.2.11.jar"
BOOT = MOD + "motiquies-updater.jar"
RETRY = MOD + "motiquies-update-recovery-1.0.0.jar"
VOICE = MOD + "voicechat-neoforge-1.21.1-2.6.21.jar"
JADE = MOD + "Jade-1.21.1-NeoForge-15.10.6.jar"
ADDON = MOD + "jadeliquid-0.1.0-mqs352.jar"
NEXT_COUNT = 314
ENGINE = "Motiquies-engine-" + LOCK["engine"] + ".bin"
TEST_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)
CHUNK = 1024 * 1024


def normal(version):
    return f"Motiquies-{version}-CurseForge.zip"


def portable(version):
    return f"Motiquies-{version}-PCL2-portable.zip"


def require(value, reason):
    if not value:
        raise ValueError(reason)


def once(text, old, new):
    require(text.count(old) == 1, f"Expected one instance of {old[:60]!r}")
    return text.replace(old, new)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check(path, expected):
    require(path.is_file() and digest(path) == expected, f"Missing or changed input: {path}")
    return path


def write_json(path, value):
    path.write_bytes((json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf8"))


def safe_member(name):
    path = PurePosixPath(name)
    require(bool(name) and not path.is_absolute() and not set("\\:\0") & set(name)
            and ".." not in path.parts and path.as_posix() == name.rstrip("/"), f"Unsafe name: {name}")


def members(archive):
    seen = set()
    for entry in archive.infolist():
        safe_member(entry.filename)
        key = entry.filename.rstrip("/").casefold()
        require(key not in seen and entry.external_attr >> 28 != 0xa, f"Duplicate or linked entry: {key}")
        seen.add(key)
    return archive.infolist()


def unpack(blob):
    with ZipFile(io.BytesIO(blob)) as source:
        return {e.filename: source.read(e) for e in members(source)}


def pack_jar(files):
    out = io.BytesIO()
    with ZipFile(out, "w") as dest:
        for name, payload in files.items():
            safe_member(name)
            z = ZipInfo(name)
            z.create_system = 0
            dest.writestr(z, payload, compress_type=ZIP_DEFLATED, compresslevel=6)
    return out.getvalue()


def command(args, cwd, timeout=90):
    cwd = cwd.resolve()
    require(cwd.is_relative_to(ROOT), "QA process outside local checkout")
    env = dict(os.environ, TMP=str(cwd), TEMP=str(cwd))
    for key in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS", "CLASSPATH"):
        env.pop(key, None)
    p = subprocess.run([str(a) for a in args], creationflags=TEST_FLAGS, cwd=cwd, env=env,
                       capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL)
    s = (p.stdout + p.stderr).decode("utf8", "replace")
    require(p.returncode == 0, f"{Path(args[0]).name} exited {p.returncode}\n{s[-2600:]}")
    return s


@contextmanager
def fresh(target):
    """No overwrite. Publish a local directory only after every requested check passes."""
    out = Path(target).resolve()
    require(ROOT in out.parents and not out.exists(), "Choose a fresh child folder of release352")
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix="_tmp-") as td:
        temp = Path(td)
        staged = temp / "out"
        staged.mkdir()
        yield temp, staged
        require(not out.exists(), "Destination changed")
        staged.rename(out)


class Inputs:
    def __init__(self, config=None):
        config = Path(config or ROOT / "inputs.local.json").resolve()
        require(config.is_file(), "Provide --inputs or a local inputs.local.json from inputs.example.json")
        conf = json.loads(config.read_text("utf-8-sig"))
        fields = set(json.loads((ROOT / "inputs.example.json").read_bytes()))
        require(isinstance(conf, dict) and set(conf) == fields, "Provide exactly the paths in inputs.example.json")
        for name, value in conf.items():
            require(isinstance(value, str) and value.strip(), "Missing input path " + name)
            setattr(self, name, (config.parent / value).resolve())
        exe = ".exe" if os.name == "nt" else ""
        self.java = self.jdk / ("java" + exe)
        self.javac = self.jdk / ("javac" + exe)

    def source(self, name):
        relative = Path(name)
        key = relative.as_posix()
        require(key in LOCK["source"], f"Unpinned source {key}")
        f = self.releases / relative
        data = f.read_bytes().replace(b"\r\n", b"\n")
        require(sha(data) == LOCK["source"][key], f"Release source changed: {key}")
        return data.decode("utf8")

    def verify(self, *, old=False, build=False):
        require(sys.version_info >= (3, 12), "Python 3.12 or later required")
        for key in ("standard351", "portable351"):
            check(getattr(self, key), LOCK[key])
        if old:
            check(self.standard350, LOCK["standard350"])
            check(self.engine, LOCK["engine"])
            for name, value in LOCK["signed351"].items():
                check(self.signed351 / name, value)
            archive = normal(BASE)
            check(self.signed351 / archive, LOCK["unsigned"][archive])
            for name, (_, _, length, value) in LOCK["external"].items():
                require(check(self.extras / name, value).stat().st_size == length, f"Size: {name}")
        for rel in LOCK["source"]:
            self.source(rel)
        if old or build:
            require(command([self.javac, "-version"], ROOT).strip() == "javac " + LOCK["jdk"],
                    "Use Temurin JDK " + LOCK["jdk"])
        if build:
            self.sdk_files = [check(self.sdk / n, h) for n, h in LOCK["sdk"].items()]

    def compile(self, sources, dest, extra, *, sdk=False):
        dest.mkdir(parents=True, exist_ok=False)
        cp = os.pathsep.join(map(str, [*extra, *(self.sdk_files if sdk else [])]))
        arguments = ["--release", "21", "-encoding", "UTF-8", "-proc:none", "-g:source,lines",
                     "-cp", cp, "-d", dest, *sorted(sources)]
        argfile = dest / "javac.args"
        argfile.write_text("\n".join('"' + str(a).replace("\\", "/") + '"' for a in arguments),
                           "utf8", newline="\n")
        command([self.javac, "-J-Xmx480m", "-J-XX:ActiveProcessorCount=2", "@" + str(argfile)], dest)
        return {p.relative_to(dest).as_posix(): p.read_bytes() for p in sorted(dest.rglob("*.class"))}

    def run_java(self, cp, entry, args, cwd):
        return command([self.java, "-Xmx360m", "-XX:ActiveProcessorCount=2",
                        "-Dfile.encoding=UTF-8", "-ea", "-cp", os.pathsep.join(map(str, cp)),
                        entry, *args], cwd)


def toolchain():
    return {"python": sys.version.split()[0], "zlib": zlib.ZLIB_RUNTIME_VERSION,
            "zlib-ng": getattr(zlib, "ZLIBNG_VERSION", None), "jdk": LOCK["jdk"]}
