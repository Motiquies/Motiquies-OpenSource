"""Rebuild the production Tom Storage cache overlay from the locked client base."""

import argparse
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


CLIENT_SHA = "35851f83707f11afa52113f8424e3c99c1d67ebc1e2f76b8ea938dc7be6ab740"
SOURCE_SHA = "93355edca57ccfb77d287d131b3777d979575f9c5cfbc9c89f750ec154ca02bd"
TARGET_SHA = "d0ee64f30f29f43653107b74ed4f9f87765a435cbb42f7d78d211261874227ad"
NEOFORGE = "neoforge-21.1.248-client.jar"
PREFIX = "com/tom/storagemod/inventory/PlatformInventoryAccess"
NEW_CLASS = PREFIX + "$BlockInventoryAccess$CachedItemHandler.class"


def sha(path):
    """Return the SHA-256 hex digest of a file using streaming reads."""
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def main():
    """Patch, compile, verify, and package the Tom Storage overlay JAR."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("base", "source", "patch", "sdk", "javac", "output"):
        parser.add_argument("--" + option, required=True, type=Path)
    args = parser.parse_args()
    if sha(args.base) != CLIENT_SHA or sha(args.source) != SOURCE_SHA:
        raise ValueError("Tom Storage client JAR or canonical source differs from the lock")
    patched_neoforge = args.sdk / NEOFORGE
    if not patched_neoforge.is_file():
        raise ValueError(f"The SDK must include the installed NeoForge compile JAR {NEOFORGE}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        work = Path(tmp).resolve()
        src = work / "PlatformInventoryAccess.java"
        src.write_bytes(args.source.read_bytes())
        options = ["--unidiff-zero", "--whitespace=nowarn", args.patch.resolve()]
        subprocess.run(["git", "apply", "--check", *options], cwd=work, check=True)
        subprocess.run(["git", "apply", *options], cwd=work, check=True)
        src.write_bytes(src.read_bytes().replace(b"\r\n", b"\n"))
        # Normalize line endings, then require the exact archived source bytes.
        if sha(src) != TARGET_SHA:
            raise ValueError("Tom Storage overlay source does not match the archived production source")
        classes = work / "classes"
        libs = [args.base, patched_neoforge, *sorted(p for p in args.sdk.glob("*.jar") if p != patched_neoforge)]
        subprocess.run(
            [args.javac, "--release", "21", "-proc:none", "-g", "-implicit:none", "-sourcepath", "",
             "-encoding", "UTF-8", "-cp", os.pathsep.join(map(str, libs)), "-d", classes, src],
            check=True,
        )
        compiled = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
        if len(compiled) != 7 or NEW_CLASS not in compiled or any(not k.startswith(PREFIX) for k in compiled):
            raise ValueError("Unexpected Tom Storage overlay class set")
        with ZipFile(args.base) as before:
            if compiled.keys() - set(before.namelist()) != {NEW_CLASS}:
                raise ValueError("Unexpected Tom Storage archive layout")
            # Copy baseline members in order and append the single new class.
            with ZipFile(args.output, "x", ZIP_DEFLATED) as jar:
                for name in before.namelist():
                    jar.writestr(name, compiled[name] if name in compiled else before.read(name))
                jar.writestr(NEW_CLASS, compiled[NEW_CLASS])


if __name__ == "__main__":
    main()
