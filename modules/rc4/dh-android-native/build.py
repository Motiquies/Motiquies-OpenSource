"""Recompile the Motiquies Android DH Native Zstd sources into a deterministic maintenance JAR."""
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
TARGET = "motiquies-dh-android-native-0.1.3.jar"
HISTORICAL_SHA256 = "17ff7d7eac7f94546c839cf1478ec83752c53fb498d0f6485a34f6f2c9a675c8"
HISTORICAL_BYTES = 560408
TIMESTAMP = (2026, 11, 24, 0, 0, 0)
NATIVE = {'arm64-v8a': ('arm64-v8a/libzstd-jni_dh-1.5.7-6.so', 'motiquies/dh/zstd/1.5.7-6/arm64-v8a/libzstd-jni_dh-1.5.7-6.so'), 'x86_64': ('x86_64/libzstd-jni_dh-1.5.7-6.so', 'motiquies/dh/zstd/1.5.7-6/x86_64/libzstd-jni_dh-1.5.7-6.so')}


def digest(data):
    """Return the lowercase SHA-256 hex digest of bytes."""
    return hashlib.sha256(data).hexdigest()


def main():
    """Compile module sources and locked native libraries into a deterministic maintenance JAR."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk-root", required=True, type=Path,
                        help="External folder with NeoForge, Minecraft, Mixin, ASM and module-specific compile JARs")
    parser.add_argument("--java-home", required=True, type=Path, help="JDK 21 home")
    parser.add_argument("--output", required=True, type=Path, help="New output directory outside the repository")
    parser.add_argument("--extra-jars", nargs="*", default=[], type=Path,
                        help="Additional external compile JARs (for example DistantHorizons or WorldEdit)")
    parser.add_argument("--native-dir", type=Path,
                        help="External folder with the locked Android .so files (required when NATIVE is non-empty)")
    args = parser.parse_args()
    sdk, java_home = args.sdk_root.resolve(strict=True), args.java_home.resolve(strict=True)
    output = args.output.resolve()
    # Keep outputs outside the repository and input directories, and refuse to overwrite existing output.
    if output == ROOT or output.is_relative_to(ROOT) or output in (sdk, java_home):
        raise SystemExit("Output must be outside the repository and input directories")
    if output.exists():
        raise SystemExit("Refusing to overwrite an existing output directory")
    javac = java_home / "bin" / ("javac.exe" if os.name == "nt" else "javac")
    classpath = [str(p) for p in sorted(sdk.glob("*.jar"))]
    classpath += [str(p.resolve(strict=True)) for p in args.extra_jars]
    sources = sorted((ROOT / "src/main/java").rglob("*.java"))
    if not sources:
        raise SystemExit("No Java sources found")
    # Compile with fixed JDK 21 flags without annotation processing.
    with tempfile.TemporaryDirectory(prefix="motiquies-rebuild-") as temporary:
        classes = Path(temporary)
        subprocess.run([str(javac), "--release", "21", "-encoding", "UTF-8", "-proc:none",
                        "-cp", os.pathsep.join(classpath), "-d", str(classes),
                        *[str(p) for p in sources]], check=True)
        files = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
    for p in sorted((ROOT / "src/main/resources").rglob("*")):
        if p.is_file():
            files[p.relative_to(ROOT / "src/main/resources").as_posix()] = p.read_bytes()
    if NATIVE:
        if args.native_dir is None:
            raise SystemExit("This module needs --native-dir with the locked Android .so files")
        native_root = args.native_dir.resolve(strict=True)
        manifest_path = ROOT / "src/main/resources" / "motiquies/dh/zstd/1.5.7-6/sha256.properties"
        # Locked .so digests are stored as key=sha256 lines in the resource manifest.
        expected = dict(line.split("=", 1) for line in manifest_path.read_text(encoding="utf-8").splitlines() if "=" in line)
        for key, jar_path in NATIVE.items():
            source_name, destination = jar_path
            source = native_root.joinpath(*source_name.split("/"))
            if not source.is_file() or digest(source.read_bytes()) != expected[key]:
                raise SystemExit(f"Missing or different locked native library: {source_name}")
            files[destination] = source.read_bytes()
    buffer = io.BytesIO()
    # Deterministic ZIP metadata: fixed timestamp, DOS system, 0600 mode, deflate level 6, sorted entries.
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 0
            info.external_attr = 0o600 << 16
            archive.writestr(info, files[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    artifact = buffer.getvalue()
    output.mkdir(parents=True)
    (output / TARGET).write_bytes(artifact)
    shutil.copyfile(ROOT / "LICENSE", output / "LICENSE")
    print(f"{digest(artifact)}  {TARGET}")
    print(f"Historical reference SHA-256: {HISTORICAL_SHA256} ({HISTORICAL_BYTES} bytes)")


if __name__ == "__main__":
    main()
