"""Build just the recovery add-on. No game directory, signing service or network required."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
LOCK = json.loads((HERE.parent / "bridge-350/inputs.lock.json").read_bytes())
JAR = "motiquies-update-recovery-1.0.0.jar"


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def add(archive, name, payload):
    info = zipfile.ZipInfo(name, (2000, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    # Stored for stable bytes across zlib implementations.
    archive.writestr(info, payload, compress_type=zipfile.ZIP_STORED)


def build(bin_dir, sdk, menu, output):
    if output.exists() or output.is_relative_to(HERE) or output.is_relative_to(sdk):
        raise ValueError("choose a new output directory outside the module and SDK")
    # Compile against the oldest deployed menu ABI. It stays in the original game.
    if sha(menu) != "dd8fbdbb9923fe0d55a8c480efa43dbfa228266b51cb8c0908829da197ab109b":
        raise ValueError("expected the unmodified 3.4.3 Motiquies menus JAR")
    cp = [str(menu)]
    for name, want in LOCK["sdk"].items():
        path = sdk / name
        if name != path.name or path.resolve() != path or sha(path) != want:
            raise ValueError("SDK checksum mismatch " + name)
        cp.append(str(path))
    exe = ".exe" if os.name == "nt" else ""
    javac = bin_dir / ("javac" + exe)
    java = bin_dir / ("java" + exe)
    if subprocess.check_output([javac, "-version"], text=True).strip() != "javac " + LOCK["jdk"]:
        raise ValueError("use the locked JDK " + LOCK["jdk"])
    with tempfile.TemporaryDirectory(prefix="mqr-build-") as tmp:
        classes = Path(tmp) / "classes"
        tests = Path(tmp) / "tests"
        classes.mkdir()
        tests.mkdir()
        cmd = [javac, "--release", "21", "-proc:none", "-encoding", "UTF-8", "-g:source,lines", "-cp"]
        src = sorted((HERE / "src").rglob("*.java"))
        subprocess.run([*cmd, os.pathsep.join(cp), "-d", classes, *src], check=True)
        subprocess.run([*cmd, str(classes), "-d", tests, *sorted((HERE / "test").rglob("*.java"))], check=True)
        subprocess.run([java, "-ea", "-cp", os.pathsep.join([str(classes), str(tests)]),
                        "org.motiquies.retry.GateTest", str(Path(tmp) / "fixture")], check=True)
        output.mkdir(parents=True)
        jar = output / JAR
        with zipfile.ZipFile(jar, "x") as z:
            add(z, "META-INF/MANIFEST.MF", b"Manifest-Version: 1.0\r\nAutomatic-Module-Name: motiquies.retry\r\n\r\n")
            add(z, "META-INF/LICENSE-Motiquies-Retry.txt", (HERE / "LICENSE").read_bytes().replace(b"\r\n", b"\n"))
            for base in [HERE / "resources", classes]:
                for path in sorted(base.rglob("*")):
                    if path.is_file():
                        content = path.read_bytes()
                        add(z, path.relative_to(base).as_posix(), content if base == classes else content.replace(b"\r\n", b"\n"))
        checksum = f"{sha(jar)}  {jar.name}\n"
        (output / (JAR + ".sha256")).write_bytes(checksum.encode("ascii"))
        print(checksum, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("jdk_bin", type=Path)
    parser.add_argument("sdk", type=Path)
    parser.add_argument("menu", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.jdk_bin.resolve(), args.sdk.resolve(), args.menu.resolve(), args.out.resolve())
