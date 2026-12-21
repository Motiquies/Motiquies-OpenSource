"""Compile stable client components with verified recipes and stage exact output."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT
BASE = ROOT / "archive/rc4c-handoff/rebuild-baseline/stable-3.4.0-client.json"
EXTRAS = (
    "gd656-online-roster", "map-facing", "phantom-fluid", "railways-atlas-compat",
    "wilderness-sable-portal-compat", "wilderness-dynamic-jei", "pottery",
)


def sha(path):
    """Return the SHA-256 hex digest of a file without loading it into memory."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def build(args):
    """Build the stable client extras and stage byte-verified JARs into ``args.staging``.

    Each built JAR must match the pinned 3.4.0 client manifest in size and
    SHA-256 before it is copied into the staged CurseForge build.
    """
    sys.path.insert(0, str(PUBLIC / "rebuild/from-upstream"))
    from build import build_extra

    args.sdk = args.sdk.resolve(strict=True)
    args.java_home = args.java_home.resolve(strict=True)
    java = args.java_home / "bin" / ("javac.exe" if sys.platform == "win32" else "javac")
    staging = args.staging.resolve(strict=True)
    if not (staging / "manifest.json").is_file() or not (staging / "overrides/mods").is_dir():
        raise ValueError("Expected a staged CurseForge build")
    targets = json.loads(BASE.read_bytes())["overrides"]

    # All compilation happens in a temporary work directory; the checkout stays untouched.
    with tempfile.TemporaryDirectory(prefix="motiquies-stable-mods-") as temp:
        work = Path(temp).resolve()
        options = SimpleNamespace(sdk=args.sdk, java_home=args.java_home)
        jars = [build_extra(slug, options, work) for slug in EXTRAS]
        if any(p is None for p in jars):
            raise ValueError("Missing pinned SDK inputs")
        pattern = ROOT / "modules/neoforge-1.21.1/rc3-historical-compat/build.py"
        pattern_output = work / "pattern"
        subprocess.run([sys.executable, "-B", pattern, "pattern", java, args.sdk,
                        pattern_output], check=True)
        jars.append(pattern_output / "motiquies-pattern-schematics-disconnect-fix-0.0.1.jar")
        dnd = ROOT / "modules/rc4/dnd-legacy-core/build.py"
        dnd_jar = work / "motiquies-dnd-legacy-0.1.1.jar"
        subprocess.run([sys.executable, "-B", dnd, java, args.sdk, args.flywheel.resolve(strict=True),
                        dnd_jar], check=True)
        jars.append(dnd_jar)
        if args.dnd_original:
            translation = ROOT / "modules/dnd-zh/build.py"
            subprocess.run([sys.executable, "-B", translation, java, args.sdk,
                            args.dnd_original.resolve(strict=True), work], check=True)
            jars.append(work / "motiquies-dnd-zh-1.0.0.jar")
        if args.restaurant_original:
            builder = ROOT / "modules/3.3.0/restaurant-metadata-9a65cefd/build_restaurant_metadata.py"
            artifact = work / "maid_restaurant-0.2.9+motiquies-metadata.1.jar"
            subprocess.run([sys.executable, "-B", builder,
                            args.restaurant_original.resolve(strict=True),
                            artifact, work / "restaurant-metadata-receipt.json"], check=True)
            jars.append(artifact)
        if args.meter_spark:
            meter = ROOT / "modules/neoforge-1.21.1/frame-meter/build.py"
            subprocess.run([sys.executable, "-B", meter, args.sdk, work, java,
                            args.meter_spark.resolve(strict=True)], check=True)
            jars.append(work / "motiquies-meter-0.2.0.jar")
        if args.frame_pacing_sdk:
            pacing = ROOT / "modules/neoforge-1.21.1/frame-pacing/build.py"
            subprocess.run([sys.executable, "-B", pacing, "--sdk",
                            args.frame_pacing_sdk.resolve(strict=True), "--javac", java,
                            "--output", work], check=True)
            jars.append(work / "motiquies-frame-pacing-0.1.4.jar")
        copies = []
        for jar in jars:
            relative = f"overrides/mods/{jar.name}"
            expected = targets[relative]
            # Reject non-reproducible builds before staging anything.
            if jar.stat().st_size != expected["bytes"] or sha(jar) != expected["sha256"]:
                raise ValueError(f"Built JAR differs from the stable release: {jar.name}")
            target = staging / relative
            if target.resolve() != target:
                raise ValueError(f"Unexpected staged path: {relative}")
            if target.exists():
                if not target.is_file() or sha(target) != expected["sha256"]:
                    raise ValueError(f"Existing staged file differs: {relative}")
            else:
                copies.append((jar, target))
        # Copy only after every JAR has been verified against the manifest.
        for jar, target in copies:
            shutil.copyfile(jar, target)
    print(f"Verified {len(jars)} stable JARs. Staged {len(copies)} new files.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--staging", type=Path, required=True)
    cli.add_argument("--sdk", type=Path, required=True)
    cli.add_argument("--java-home", type=Path, required=True)
    cli.add_argument("--flywheel", type=Path, required=True)
    cli.add_argument("--dnd-original", type=Path, help="Pinned author JAR for the Chinese localization build")
    cli.add_argument("--restaurant-original", type=Path, help="Pinned author JAR for Maid Restaurant metadata")
    cli.add_argument("--meter-spark", type=Path, help="Pinned spark JAR for the Frame Meter build")
    cli.add_argument("--frame-pacing-sdk", type=Path, help="Pinned SDK for the Frame Pacing build")
    build(cli.parse_args())
