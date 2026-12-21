"""Offline compiler/contract runner; never starts Minecraft or edits the QA instance."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import zipfile
import argparse
import tempfile
from verify_production_artifact import verify as verify_production_artifact

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("mode", nargs="?", default="candidate", choices=["baseline", "candidate"])
parser.add_argument("--release-root", required=True, type=Path)
parser.add_argument("--output", required=True, type=Path)
parser.add_argument("--legacy-shim", required=True, type=Path, help="Frozen reviewed 1.0.2-e36 artifact, read-only parity input")
options = parser.parse_args()
RELEASE = options.release_root.resolve()
GAME = RELEASE / "qa-client330/game"
LIBS = RELEASE / "qa-client330/original/.minecraft/libraries"
TOM = GAME / "mods/toms_storage-neoforge-1.21.1-2.4.1-perf5.2.jar"
JEI = GAME / "mods/jei-1.21.1-neoforge-19.44.0.403.jar"
OUTPUT = options.output.resolve()
OUTPUT.mkdir(parents=True, exist_ok=True)
BUILD = Path(tempfile.mkdtemp(prefix="run-", dir=OUTPUT))
JAVA_HOME = Path(os.environ.get("TOM_JEI_JAVA_HOME", "C:/Program Files/Eclipse Adoptium/jdk-21.0.10.7-hotspot"))
EXPECTED = "35851f83707f11afa52113f8424e3c99c1d67ebc1e2f76b8ea938dc7be6ab740"
# Lock the reviewed Tom, JEI, and legacy-shim artifacts before compiling against them.
assert hashlib.sha256(TOM.read_bytes()).hexdigest() == EXPECTED, "Unrecognized modified Tom JAR"
JEI_EXPECTED = "31890ccbaf93cf90e2816b8f7cfb5a1340fe20bd8a1680a84e0050f7e07769bd"
assert hashlib.sha256(JEI.read_bytes()).hexdigest() == JEI_EXPECTED, "Unrecognized JEI JAR"
LEGACY = options.legacy_shim.resolve()
LEGACY_SHA = "8c27f6ae3b2b93964314714b101a9672fdaddd211d0547c58652be79c0234ae4"
assert hashlib.sha256(LEGACY.read_bytes()).hexdigest() == LEGACY_SHA, "Unrecognized reviewed shim"


def run(args, log):
    """Run a subprocess, save combined output to the build log, and return its exit code."""
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    (BUILD / log).write_text(result.stdout + result.stderr, encoding="utf-8")
    print(result.stdout + result.stderr, end="")
    return result.returncode


def compile_sources(sources, output, cp, name):
    """Compile Java sources via a quoted argfile and write a log, exiting on failure."""
    output.mkdir(exist_ok=True)
    args = ["-encoding", "UTF-8", "--release", "21", "-proc:none", "-classpath", cp, "-d", str(output)]
    args.extend(str(source) for source in sources)
    argfile = BUILD / (name + ".args")
    argfile.write_text("\n".join('"' + s.replace("\\", "/") + '"' for s in args), encoding="utf-8")
    if run([str(JAVA_HOME / "bin/javac.exe"), "@" + str(argfile)], name + ".log"):
        raise SystemExit("Compilation failed: " + name)


mode = options.mode
# Exclude bundled ASM 9.3 so the newer SDK ASM/Mixin classes are used.
libraries = sorted(path for path in LIBS.rglob("*.jar") if not
                   ("/org/ow2/asm/" in path.as_posix() and "/9.3/" in path.as_posix()))
cp = os.pathsep.join(str(path) for path in [TOM, JEI, *libraries])
tests = BUILD / "tests"
compile_sources(sorted((ROOT / "test").rglob("*.java")), tests, cp, "tests")
classes = BUILD / "classes"
if mode != "baseline":
    compile_sources(sorted((ROOT / "src/main/java").rglob("*.java")), classes, cp, "main")
if mode != "baseline":
    artifact = OUTPUT / "motiquies-tom-jei-isolation-1.0.3-production.jar"
    # Refuse to overwrite a previously generated production candidate.
    assert not artifact.exists(), "Refusing to overwrite a frozen candidate"
    with zipfile.ZipFile(artifact, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        # Fixed timestamps keep the candidate archive reproducible.
        archive.writestr(zipfile.ZipInfo("META-INF/MANIFEST.MF", (2026, 11, 16, 0, 0, 0)), "Manifest-Version: 1.0\r\n\r\n")
        for base in [classes, ROOT / "src/main/resources"]:
            for path in sorted(base.rglob("*")):
                if path.is_file():
                    info = zipfile.ZipInfo(path.relative_to(base).as_posix(), (2026, 11, 16, 0, 0, 0))
                    archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(artifact) as check:
        assert check.testzip() is None
        # Only this module's own classes may be bundled.
        assert all(not name.endswith(".class") or name.startswith("org/motiquies/tomjei/") for name in check.namelist()), "Third-party classes bundled"

test_cp = os.pathsep.join([str(tests), str(artifact) if mode != "baseline" else str(classes), cp])
java = [str(JAVA_HOME / "bin/java.exe"), "-Dfile.encoding=UTF-8"]
if mode != "baseline":
    # Register offline Mixin services for deterministic bytecode transforms without a game process.
    services = tests / "META-INF/services"
    services.mkdir(parents=True, exist_ok=True)
    (services / "org.spongepowered.asm.service.IMixinService").write_text("org.motiquies.tomjei.OfflineMixinService\n")
    (services / "org.spongepowered.asm.service.IGlobalPropertyService").write_text("org.motiquies.tomjei.OfflineProperties\n")
    transform_cp = os.pathsep.join([str(tests), str(artifact), cp])
    status = run(java + ["-Dtom.original.jar=" + str(TOM), "-cp", transform_cp,
                        "-Dtom.jei.jar=" + str(JEI),
                        "-Dtom.minecraft.jar=" + str(LIBS / "net/minecraft/client/1.21.1-20240808.144430/client-1.21.1-20240808.144430-srg.jar"),
                        "org.motiquies.tomjei.MixinBytecodeContractTest", str(BUILD / "transformed")], "mixin-bytecode.log")
    if status:
        raise SystemExit(status)
status = run(java + ["-Dtom.transformed.dir=" + str(BUILD / "transformed"), "-cp", test_cp,
                    "org.motiquies.tomjei.SearchIsolationContractTest", mode], mode + "-contracts.log")
if status:
    raise SystemExit(status)
# A baseline run must observe the original failure; only a candidate run may pass.
if mode == "baseline":
    raise SystemExit("Baseline unexpectedly passed")
# Run the focused event-chain regression and verify the production archive contents.
focus = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "build_focus.py"), "--qa-root", str(RELEASE / "qa-client330"),
                        "--output", str(BUILD / "focus"), "--transformed", str(BUILD / "transformed"), "--classes", str(artifact)])
if focus.returncode: raise SystemExit(focus.returncode)
verify_production_artifact(artifact)
status = run(java + ["-cp", test_cp, "org.motiquies.tomjei.ProductionBehaviorParityTest", str(LEGACY), str(artifact)], "production-parity.log")
if status: raise SystemExit(status)
# Re-check read-only inputs after all tests to prove the QA instance was untouched.
assert hashlib.sha256(TOM.read_bytes()).hexdigest() == EXPECTED
assert hashlib.sha256(JEI.read_bytes()).hexdigest() == JEI_EXPECTED
assert hashlib.sha256(LEGACY.read_bytes()).hexdigest() == LEGACY_SHA
manifest = {"releaseEligible": False, "actualGameExecuted": False, "instanceChanged": False,
            "thirdPartyClassesBundled": False,
            "originalTomSha256": EXPECTED, "jeiSha256": JEI_EXPECTED, "runDirectory": BUILD.name,
            "reviewedLegacyShimSha256": LEGACY_SHA, "diagnosticClassesBundled": False,
            "productionMethodParityVerified": True,
            "candidate": artifact.name, "candidateSha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
            "validationLevel": "offline adapter contracts and exact target bytecode; game QA required"}
(OUTPUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(json.dumps(manifest, indent=2))
