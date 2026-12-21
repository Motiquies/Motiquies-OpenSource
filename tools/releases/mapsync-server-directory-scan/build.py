# SPDX-License-Identifier: GPL-3.0-only
"""Recompile the deployed MapSyncer directory scan patch from its pinned source."""

import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


BASE_JAR = "494940d5a2eebb3df760d91ef7342acb708ff32dc55520b90828001839feae8d"
SOURCE = "production-src/ServerSyncHandlerLogic.java"
REFERENCE_CLASSES = {
    "com/mapsyncer/server/RegionFiles.class",
    "com/mapsyncer/server/ServerSyncHandlerLogic.class",
}


def sha(path):
    """Return the SHA-256 hex digest of a file using streaming reads."""
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def patched(source):
    """Apply the directory-scan replacement patch to the pinned Java source.

    Replaces the three ``Files.walk`` scan sites with ``RegionFiles.scan`` and
    treats cancelled/interrupted syncs for a non-current session as a debug
    no-op. Raises if any expected anchor is missing or applied twice.
    """
    for directory in ("dimDir", "dimCacheDir", "absCacheDir"):
        statement = f"try (Stream<Path> stream = Files.walk({directory})) {{"
        if source.count(statement) != 1:
            raise ValueError(f"Unexpected scan site for {directory}")
        source = source.replace(statement, "try {", 1)
        if directory == "absCacheDir":
            source = source.replace(
                'allZipPaths = stream.filter(p -> p.toString().endsWith(".zip")).toList();',
                "allZipPaths = RegionFiles.scan(absCacheDir, false);",
                1,
            ).replace(
                'LOGGER.error("Failed to walk cache directory", e);\n                allZipPaths = List.of();',
                'throw new java.io.UncheckedIOException("Cannot enumerate map cache", e);',
                1,
            )
        else:
            source = source.replace(
                'stream.anyMatch(p -> p.toString().endsWith(".zip"))',
                f"!RegionFiles.scan({directory}, true).isEmpty()",
                1,
            )
    source = source.replace(
        "if (e instanceof InterruptedException) Thread.currentThread().interrupt();",
        """if (e instanceof InterruptedException) {
                    Thread.currentThread().interrupt();
                    if (!ServerSyncSession.isCurrent(playerId, syncVersion)) {
                        LOGGER.debug("Previous map sync ended after disconnect or cancellation");
                        return;
                    }
                }""",
        1,
    )
    if source.count("RegionFiles.scan(") != 3 or "allZipPaths = List.of();" in source or "Previous map sync ended" not in source:
        raise ValueError("MapSyncer scan patch did not apply completely")
    return source


def main():
    """Verify pinned inputs, compile the scan patch, and emit a reproducible JAR."""
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("base", "upstream", "sdk", "java-home", "output"):
        parser.add_argument("--" + argument, type=Path, required=True)
    args = parser.parse_args()
    if sha(args.base) != BASE_JAR:
        raise ValueError("MapSyncer base JAR digest does not match the production baseline")
    upstream = args.upstream
    provenance = json.loads((upstream / "PRODUCTION-PROVENANCE.json").read_text(encoding="utf-8"))
    if sha(upstream / SOURCE) != provenance["sourceFilesSha256"][SOURCE]:
        raise ValueError("MapSyncer base source digest does not match its production lock")
    inputs = json.loads((upstream / "dependencies.lock.json").read_text(encoding="utf-8"))["classpath"]
    dependencies = [args.base.resolve()]
    for record in inputs:
        if record.get("root") == "base":
            continue
        path = args.sdk / record["path"]
        if sha(path) != record["sha256"]:
            raise ValueError(f"Unexpected SDK digest for {record['path']}")
        dependencies.append(path.resolve())
    bin_dir = args.java_home / "bin"
    own = Path(__file__).resolve().parent
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Compile and self-check in a disposable directory next to the output.
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        work = Path(tmp).resolve()
        src = work / "ServerSyncHandlerLogic.java"
        src.write_text(patched((upstream / SOURCE).read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        argsfile = work / "javac.args"
        terms = ["--release", "21", "-proc:none", "-encoding", "UTF-8", "-cp",
                 os.pathsep.join(map(str, dependencies)), "-d", work, src,
                 own / "RegionFiles.java", own / "ScanCheck.java"]
        argsfile.write_text("\n".join('"' + str(v).replace("\\", "/") + '"' for v in terms), encoding="utf-8")
        subprocess.run([bin_dir / "javac", "@" + str(argsfile)], check=True)
        subprocess.run([bin_dir / "java", "-cp", work, "com.mapsyncer.server.ScanCheck", work], check=True)
        replacements = {p.relative_to(work).as_posix(): p.read_bytes()
                        for p in work.rglob("*.class") if not p.name.startswith("ScanCheck")}
        with ZipFile(args.base) as base:
            # Only the two expected classes may differ from the production baseline.
            modified = {name for name, data in replacements.items()
                        if name not in base.namelist() or data != base.read(name)}
            if modified != REFERENCE_CLASSES:
                raise ValueError(f"Unexpected modified MapSyncer classes: {sorted(modified)}")
            # Preserve baseline member order so archive output is deterministic.
            with ZipFile(args.output, "x", ZIP_DEFLATED) as artifact:
                for name in base.namelist():
                    artifact.writestr(name, replacements.pop(name) if name in replacements else base.read(name))
                for name, data in replacements.items():
                    artifact.writestr(name, data)
    print("Built", args.output.name, sha(args.output))


if __name__ == "__main__":
    main()
