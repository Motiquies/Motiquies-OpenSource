"""Rebuild the first-party motiquies_steady 0.3.4 server JAR from source."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
TARGET = "motiquies_steady-0.3.4.jar"
TARGET_SHA256 = "a1cac9405574b92530524c3bf8af0fc5fe428c2afe000a810796099ddefb8da4"
SIMULATED = {
    "patterns": ("simulated-1.2.1*.jar", "lab22-sim.jar", "create-aeronautics*.jar"),
    "sha256": "4c614f44a2357ee51778d134825d8d6daf401daecadad36fe993a9fbe75716c4",
}
OFFROAD = ("offroad-1.2.1*.jar", "lab22-offroad.jar")
OFFROAD_SHA256 = "4a9bae2b94bd006c13be8536f0769f9d61e16195b70f728a10c6d8818f9114dc"
SOURCES = (
    "src/main/java/moe/motiquies/steady/Steady.java",
    "src/main/java/moe/motiquies/steady/Scope.java",
    "src/main/java/moe/motiquies/steady/Rebound.java",
    "src/main/java/moe/motiquies/steady/mix/Wheel.java",
)
TARGET_ENTRIES = (
    "moe/motiquies/steady/mix/Wheel.class",
    "moe/motiquies/steady/Rebound.class",
    "moe/motiquies/steady/Scope.class",
    "moe/motiquies/steady/Steady.class",
    "META-INF/neoforge.mods.toml",
    "motiquies_steady.mixins.json",
)
TIMESTAMP = (2026, 12, 18, 21, 45, 24)


def digest(path):
    """Return the SHA-256 hex digest of a file."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def find_one(directory, patterns, expected, label):
    """Locate exactly one matching input JAR and verify its pinned SHA-256."""
    found = []
    for pattern in patterns:
        found.extend(p for p in sorted(directory.glob(pattern)) if p.is_file() and p not in found)
    if len(found) != 1 or digest(found[0]) != expected:
        raise SystemExit(f"Missing or different locked {label} JAR")
    return found[0]


def package(classes):
    """Package compiled classes and resources in fixed order with the historical ZIP metadata."""
    files = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
    files["META-INF/neoforge.mods.toml"] = (ROOT / "src/main/resources/META-INF/neoforge.mods.toml").read_bytes()
    files["motiquies_steady.mixins.json"] = (ROOT / "src/main/resources/motiquies_steady.mixins.json").read_bytes()
    if set(files) != set(TARGET_ENTRIES):
        raise SystemExit(f"Unexpected compiled classes: {sorted(set(files) - set(TARGET_ENTRIES))}")
    # TARGET_ENTRIES order, TIMESTAMP, host system and mode reproduce the released JAR.
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name in TARGET_ENTRIES:
            info = zipfile.ZipInfo(name, TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 0
            info.external_attr = 0o600 << 16
            archive.writestr(info, files[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    return buffer.getvalue()


def main():
    """Verify locked dependencies, compile the four sources and rebuild the pinned JAR."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk-root", required=True, type=Path,
                        help="External folder with NeoForge 21.1.248, Minecraft 1.21.1, JOML, Sable 1.2.2.1, Sponge Mixin and MixinExtras jars")
    parser.add_argument("--mods-dir", required=True, type=Path,
                        help="External folder with the locked Create Simulated 1.2.1 and Create Offroad 1.2.1 jars")
    parser.add_argument("--java-home", required=True, type=Path, help="JDK 21 home")
    parser.add_argument("--output", required=True, type=Path, help="New output directory outside the repository")
    args = parser.parse_args()
    sdk, mods = args.sdk_root.resolve(strict=True), args.mods_dir.resolve(strict=True)
    java_home = args.java_home.resolve(strict=True)
    output = args.output.resolve()
    # Keep the new output outside the repository and all read-only inputs.
    if output == ROOT or output.is_relative_to(ROOT) or output in (sdk, mods, java_home):
        raise SystemExit("Output must be outside the repository and input directories")
    if output.exists():
        raise SystemExit("Refusing to overwrite an existing output directory")
    javac = java_home / "bin" / ("javac.exe" if os.name == "nt" else "javac")
    # Both historical dependency JARs are hash-locked before compilation.
    simulated = find_one(mods, SIMULATED["patterns"], SIMULATED["sha256"], "Create Simulated")
    find_one(mods, OFFROAD, OFFROAD_SHA256, "Create Offroad")
    # Compile the pinned sources only against SDK JARs and the verified Simulated JAR.
    with tempfile.TemporaryDirectory(prefix="motiquies-steady-") as temporary:
        classes = Path(temporary)
        classpath = [str(p) for p in sorted(sdk.glob("*.jar"))] + [str(simulated)]
        subprocess.run([str(javac), "--release", "21", "-encoding", "UTF-8", "-proc:none",
                        "-cp", os.pathsep.join(classpath), "-d", str(classes),
                        *[str(ROOT / source) for source in SOURCES]], check=True)
        artifact = package(classes)
    # The rebuilt archive must hash to the released artifact exactly.
    actual = hashlib.sha256(artifact).hexdigest()
    if actual != TARGET_SHA256:
        raise SystemExit(f"Rebuilt JAR differs from the pinned release: {actual}")
    output.mkdir(parents=True)
    (output / TARGET).write_bytes(artifact)
    shutil.copyfile(ROOT / "LICENSE", output / "LICENSE")
    print(f"{actual}  {TARGET}")


if __name__ == "__main__":
    main()
