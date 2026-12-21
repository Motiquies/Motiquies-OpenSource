"""Apply the archived 3.4.1 server login compatibility patch to the verified client base."""

import argparse
import hashlib
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


BASE = "a3de790bafff4d96313c4db6b06fe87f1cd3fbd94f5cb79208ad104419852550"
LOGIN = "46bbf450d6790b2e6f20c6b272096e6b410cde00dd9deb16e50bae3a037da795"
PATCH = "dbda7930d49e92fd55aef3331d2dca113c274f98b80dfcbaca63799864e4d5b2"
NETTY = "197fd2d6c6b4afe677d9e95bf2e36b49a0bcabdfce0583683fb73f29a3f5a407"
SOURCES = ("mixin/server/ServerLoginMixin.java", "server/LoginAttempt.java")
CLASSES = {
    "cn/alini/trueuuid/mixin/server/ServerLoginMixin$VerifiedLookup.class",
    "cn/alini/trueuuid/mixin/server/ServerLoginMixin.class",
    "cn/alini/trueuuid/server/LoginAttempt$1.class",
    "cn/alini/trueuuid/server/LoginAttempt.class",
    "cn/alini/trueuuid/server/PasswordFallback.class",
}


def check_digest(path, digest):
    """Raise ``ValueError`` unless ``path`` hashes to ``digest``."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected artifact SHA-256: {path.name}")


def run():
    """Verify locked inputs, compile the login patch, and package the server JAR."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("base", "login", "source", "patch", "sdk", "netty", "javac", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    check_digest(args.base, BASE)
    check_digest(args.login, LOGIN)
    check_digest(args.patch, PATCH)
    check_digest(args.netty, NETTY)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as directory:
        work = Path(directory).resolve()
        src, classes = work / "src", work / "classes"
        for name in SOURCES:
            target = src / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(args.source / name, target)
        subprocess.run(["git", "apply", "--check", args.patch.resolve()], cwd=src, check=True)
        subprocess.run(["git", "apply", args.patch.resolve()], cwd=src, check=True)
        dependencies = [classes, args.base, args.login, args.netty, *sorted(args.sdk.glob("*.jar"))]
        subprocess.run(
            [args.javac, "-J-Duser.language=en", "-encoding", "UTF-8", "-proc:none", "-g",
             "--release", "21", "-cp", os.pathsep.join(map(str, dependencies)), "-d", classes,
             *(src / name for name in SOURCES), src / "server/PasswordFallback.java"],
            check=True,
        )
        compiled = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
        with ZipFile(args.base) as original:
            # Exactly the pinned set of classes may change; everything else is copied verbatim.
            modified = {name for name, data in compiled.items()
                        if name not in original.namelist() or original.read(name) != data}
            if modified != CLASSES:
                raise ValueError(f"Unexpected class modifications: {sorted(modified)}")
            with ZipFile(args.output, "x", ZIP_DEFLATED) as out:
                for name in original.namelist():
                    out.writestr(name, compiled.pop(name) if name in compiled else original.read(name))
                for name, data in compiled.items():
                    out.writestr(name, data)


if __name__ == "__main__":
    run()
