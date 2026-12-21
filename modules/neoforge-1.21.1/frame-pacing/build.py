"""Compile the stable Frame Pacing module and verify the historical archive."""
import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent


def digest(data):
    """Return the lowercase SHA-256 hex digest of bytes."""
    return hashlib.sha256(data).hexdigest()


def build(args):
    """Compile sources and rebuild the byte-exact locked release JAR without overwriting outputs."""
    lock = json.loads((ROOT / "artifact.lock.json").read_bytes())
    sdk = args.sdk.resolve(strict=True)
    jars = []
    for record in lock["classpath"]:
        path = sdk / record["file"]
        # Reject paths outside the SDK root and any dependency whose bytes differ from the lock.
        if path.resolve().parent != sdk or digest(path.read_bytes()) != record["sha256"]:
            raise ValueError(f"Dependency mismatch: {path.name}")
        jars.append(path)

    with tempfile.TemporaryDirectory(prefix="motiquies-frame-pacing-") as stage:
        classes = Path(stage)
        sources = sorted((ROOT / "src").glob("*.java"))
        # Deterministic javac flags (fixed locale, release, encoding, no annotation processing).
        subprocess.run([args.javac, "-J-Duser.language=en", "--release", "21",
                        "-encoding", "UTF-8", "-proc:none", "-cp",
                        os.pathsep.join(map(str, jars)), "-d", classes, *sources], check=True)
        expected = {e["path"] for e in lock["members"] if e["path"].endswith(".class")}
        actual = {f.relative_to(classes).as_posix() for f in classes.rglob("*.class")}
        if actual != expected:
            raise ValueError("Compiled class names differ from the release")
        buffer = BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            for entry in lock["members"]:
                name = entry["path"]
                folder = classes if name.endswith(".class") else ROOT / "resources"
                data = (folder / name).read_bytes()
                if digest(data) != entry["sha256"]:
                    raise ValueError(f"Archive member differs from the release: {name}")
                # Reuse the recorded timestamp, OS, and external attributes for exact ZIP bytes.
                info = zipfile.ZipInfo(name, tuple(entry["time"]))
                info.create_system = entry["system"]
                info.external_attr = entry["externalAttributes"]
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)

    data = buffer.getvalue()
    if digest(data) != lock["sha256"]:
        raise ValueError("Archive digest differs from stable release")
    args.output.mkdir(parents=True, exist_ok=True)
    path = args.output / lock["artifact"]
    # Exclusive create refuses to replace an existing stable artifact.
    with path.open("xb") as f:
        f.write(data)
    print(f"{path.name} {digest(data)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", required=True, type=Path)
    parser.add_argument("--javac", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    build(parser.parse_args())
