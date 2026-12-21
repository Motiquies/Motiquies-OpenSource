"""Compile one reviewed RC3 component against an external flat directory of pinned JARs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "modules/rc3"


def digest(path):
    """Return the SHA-256 hex digest of a file using streaming reads."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_inputs(sdk, records):
    """Resolve locked classpath entries in ``sdk`` and verify each JAR hash.

    Input names must be plain ``.jar`` filenames whose resolved parent is the
    flat SDK directory; missing files or digest mismatches raise ``ValueError``.
    """
    paths = []
    for item in records:
        name = item["file"]
        if not name.endswith(".jar") or any(c in name for c in ":/\\"):
            raise ValueError("invalid input filename")
        p = sdk / name
        if not p.is_file() or p.resolve().parent != sdk or digest(p) != item["sha256"]:
            raise ValueError("missing or different dependency: " + name)
        paths.append(p)
    return paths


def output(path):
    """Create and return a fresh output directory outside the repository checkout."""
    path = path.resolve()
    if path == ROOT or ROOT in path.parents or path.exists():
        raise ValueError("select a new directory outside this checkout")
    path.mkdir(parents=True)
    return path


def main():
    """Parse arguments, verify locked inputs, and compile the selected RC3 module."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("module", choices=sorted(p.name for p in MODULES.iterdir() if p.is_dir()))
    cli.add_argument("--sdk", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--java-home", type=Path)
    args = cli.parse_args()
    src = MODULES / args.module
    lock = json.loads((src / "dependencies.lock.json").read_bytes())
    deps = verify_inputs(args.sdk.resolve(), lock["classpath"])
    compile_module(args.module, src, lock, deps, args.java_home, args.output)


def compile_module(module, src, lock, deps, home, destination):
    """Compile an RC3 module, verify class hashes against its lock, and run tests.

    Writes classes and a ``comparison.json`` report into a new directory under
    ``destination``; raises on JDK mismatch, class drift, or test failure.
    """
    javac, java = [str(home / "bin" / (n + (".exe" if os.name == "nt" else "")))
                   if home else n for n in ("javac", "java")]
    version = subprocess.check_output([javac, "-version"], text=True).strip()
    if not version.startswith("javac 21."):
        raise ValueError("JDK 21 required")
    target = output(destination)
    classes = target / "classes"

    def compile_tree(folder, dest, jars):
        """Compile every ``.java`` file under ``src/<folder>`` into ``dest``."""
        files = sorted((src / folder).rglob("*.java"))
        cmd = [javac, "-J-Xmx384m", "-J-XX:ActiveProcessorCount=2", "--release", "21",
               "-encoding", "UTF-8", "-proc:none", "-classpath", os.pathsep.join(map(str, jars)),
               "-d", dest, *files]
        subprocess.run(cmd, check=True)

    compile_tree("src", classes, deps)
    # Deterministic build check: every emitted class must match the locked digest.
    built = {p.relative_to(classes).as_posix(): digest(p) for p in classes.rglob("*.class")}
    if not built or built != lock["classes"]:
        raise ValueError("class mismatch: " + str(sorted(k for k in built.keys() | lock["classes"].keys()
                         if built.get(k) != lock["classes"].get(k))))
    checks = []
    if (src / "tests").exists():
        (target / "build").mkdir()
        tests = target / "tests"
        compile_tree("tests", tests, [classes, *deps])
        for f in sorted((src / "tests").glob("*Test.java")):
            package = re.search(r"package\s+([\w.]+);", f.read_text("utf8"))[1]
            check = package + "." + f.stem
            # Run each test class with assertions enabled in the output directory.
            subprocess.run([java, "-ea", "-Xmx128m", "-cp", os.pathsep.join(map(str, [classes, tests, *deps])), check],
                           cwd=target, check=True)
            checks.append(check)
    if module == "menus":
        fixed = target / "next"
        compile_tree("next", fixed, [classes, *deps])
        check = "org.motiquies.menus.WebSignsTest"
        # Exercise both classpath orders (published-first and corrected-first).
        for mode, paths in [("published",[classes,fixed]),("corrected",[fixed,classes])]:
            subprocess.run([java, "-ea", "-Xmx128m", "-cp", os.pathsep.join(map(str, [*paths, *deps])), check, mode],
                           cwd=target, check=True)
            checks.append(check + ":" + mode)
    report = dict(component=module, compiler=version, matched=len(built), tests=checks,
                  referenceClasses=lock["total"], referenceJarSha256=lock["sha256"])
    (target / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
