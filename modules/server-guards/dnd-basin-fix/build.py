"""Rebuild the RC4/fix81 Hydraulic Basin Fix JAR and its four KubeJS recipe overrides.

The historical JAR is uncompressed, uses 1980 ZIP entry timestamps and hashes
`-g:none` compiled classes with the three pinned dependency JARs. Output goes to
a new directory outside this repository. No third-party JARs are redistributed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
TARGET = "motiquies-dnd-basin-1.0.0.jar"
TARGET_SHA256 = "3467130c93e39e0e1dd0e2770e2e5f090ec5491367ddc18fd581179598bee476"
DEPENDENCIES = {
    "create-1.21.1-6.0.10.jar": "ef87fe5709f1ba1f5b8bb20a2925b5afb4669e178fd6d8bf10c167759eefe37a",
    "DnDesires-1.21.1-2.3a-BETA.jar": "d3f7f2384e8327c81671f2d48df15a0bba98ef04b727a430079cfc9145a7a379",
    "*create_connected-1.3.3-mc1.21.1.jar": "0c5eb9ffb5c8d71e6e2a39023feb85c51adfb10d38949bc47c4abbd53b351a4f",
}
CLASSES = ("PressCycle", "BasinCommit", "MatchStone")


def digest(path):
    """Return the SHA-256 hex digest of a file."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def make_jar(destination, files):
    """Write sorted entries with default 1980 timestamps and uncompressed STORE entries."""
    with zipfile.ZipFile(destination, "w") as archive:
        for name, data in sorted(files.items()):
            archive.writestr(zipfile.ZipInfo(name), data)


def main():
    """Compile the three pinned classes, package the historical JAR and copy KubeJS overrides."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk-root", required=True, type=Path,
                        help="External folder with NeoForge, Minecraft, Mixin and remaining compile JARs")
    parser.add_argument("--mods-dir", required=True, type=Path,
                        help="External folder with the three locked mod JARs")
    parser.add_argument("--java-home", required=True, type=Path, help="JDK 21 home")
    parser.add_argument("--output", required=True, type=Path, help="New output directory outside the repository")
    args = parser.parse_args()
    sdk, mods = args.sdk_root.resolve(strict=True), args.mods_dir.resolve(strict=True)
    output = args.output.resolve()
    java_home = args.java_home.resolve(strict=True)
    javac = java_home / "bin" / ("javac.exe" if os.name == "nt" else "javac")
    # Keep the new output outside the repository and all read-only inputs.
    if output == ROOT or output.is_relative_to(ROOT) or output == sdk or output == mods or output == java_home:
        raise SystemExit("Output must be outside the repository and input directories")
    if output.exists():
        raise SystemExit("Refusing to overwrite an existing output directory")
    # Locate each locked mod JAR exactly once and verify its pinned SHA-256.
    classpath = []
    for pattern, expected in DEPENDENCIES.items():
        matches = [p for p in sorted(mods.glob(pattern)) if p.is_file()]
        if len(matches) != 1 or digest(matches[0]) != expected:
            raise SystemExit(f"Missing or different locked dependency: {pattern}")
        classpath.append(str(matches[0]))
    source_root = ROOT / "src/main/java/moe/yuchan/motiquies/dnd"
    # The historical build used javac 21 with -g:none; compile into a temporary directory.
    with tempfile.TemporaryDirectory(prefix="motiquies-dnd-basin-") as temporary:
        classes = Path(temporary)
        subprocess.run([str(javac), "--release", "21", "-proc:none", "-g:none", "-encoding", "UTF-8",
                        "-cp", os.pathsep.join(classpath + [str(sdk / "*")]), "-d", str(classes),
                        *[str(source_root / (name + ".java")) for name in CLASSES]], check=True)
        files = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
    # Add the pinned metadata/resources and license before deterministic packaging.
    for name in ("META-INF/neoforge.mods.toml", "motiquies_dnd_basin.mixins.json"):
        files[name] = (ROOT / "src/main/resources" / name).read_bytes()
    files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    output.mkdir(parents=True)
    artifact = output / TARGET
    make_jar(artifact, files)
    # Whole-JAR SHA-256 must match the released artifact exactly.
    actual = digest(artifact)
    if actual != TARGET_SHA256:
        raise SystemExit(f"Rebuilt JAR differs from the pinned release: {actual}")
    (output / "LICENSE").write_bytes((ROOT / "LICENSE").read_bytes())
    for path in sorted((ROOT / "kubejs").rglob("*.json")):
        target = output / "kubejs" / path.relative_to(ROOT / "kubejs")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    print(f"{actual}  {TARGET}")
    print("Wrote KubeJS recipe overrides under", output / "kubejs")


if __name__ == "__main__":
    main()
