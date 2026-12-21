"""Offline build only. Inputs stay read-only; no game process or instance edit."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import zipfile
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--qa-root", required=True, type=Path)
parser.add_argument("--output", required=True, type=Path)
parser.add_argument("--baseline", action="store_true")
args = parser.parse_args()
build = args.output.resolve()
build.mkdir(parents=True, exist_ok=True)
game = args.qa_root.resolve() / "game"
patchouli = game / "mods/Patchouli-1.21.1-92-NEOFORGE.jar"
# Pin the exact Patchouli input before compiling or inspecting any bytecode.
assert hashlib.sha256(patchouli.read_bytes()).hexdigest() == "579f23933f1db9569f35f7770b9f2b0b6592a9389d7b3411272487bf5c77c98d", "Unsupported Patchouli input"
libs = args.qa_root.resolve() / "original/.minecraft/libraries"
jdk = Path(os.environ.get("PATCHOULI_ICONS_JAVA_HOME", "C:/Program Files/Eclipse Adoptium/jdk-21.0.10.7-hotspot")) / "bin"
# Exclude bundled ASM 9.3 so the newer SDK ASM/Mixin dependencies are used.
deps = [patchouli, *sorted(p for p in libs.rglob("*.jar") if not ("/org/ow2/asm/" in p.as_posix() and "/9.3/" in p.as_posix()))]
cp = os.pathsep.join(map(str, deps))

def run(command, name):
    """Run a command, save combined output to a log under build, and fail on nonzero exit."""
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    (build / (name + ".log")).write_text(result.stdout + result.stderr, encoding="utf-8")
    print(result.stdout + result.stderr, end="")
    if result.returncode:
        raise SystemExit(result.returncode)

def compile_java(files, output, name):
    """Compile Java sources through a quoted javac argfile and record a log."""
    output.mkdir(parents=True, exist_ok=True)
    options = ["--release", "21", "-proc:none", "-encoding", "UTF-8", "-cp", cp, "-d", str(output), *map(str, files)]
    argfile = build / (name + ".args")
    argfile.write_text("\n".join('"' + value.replace("\\", "/") + '"' for value in options), encoding="utf-8")
    run([str(jdk / "javac.exe"), "@" + str(argfile)], name)

tests = build / "tests"
compile_java(sorted((ROOT / "test").rglob("*.java")), tests, "compile-tests")
classes = build / "classes"
if not args.baseline:
    compile_java(sorted((ROOT / "src/main/java").rglob("*.java")), classes, "compile-production")
    # Register offline Mixin services so weaving runs without a game process.
    services = tests / "META-INF/services"
    services.mkdir(parents=True, exist_ok=True)
    (services / "org.spongepowered.asm.service.IMixinService").write_text("org.motiquies.patchouliicons.OfflineMixinService\n")
    (services / "org.spongepowered.asm.service.IGlobalPropertyService").write_text("org.motiquies.patchouliicons.OfflineProperties\n")
    transform_cp = os.pathsep.join([str(tests), str(classes), str(ROOT / "src/main/resources"), cp])
    # Verify exact Mixin weaving against the pinned Patchouli and Minecraft client classes.
    run([str(jdk / "java.exe"), "-Dpatchouli.original.jar=" + str(patchouli),
         "-Dpatchouli.minecraft.jar=" + str(libs / "net/minecraft/client/1.21.1-20240808.144430/client-1.21.1-20240808.144430-srg.jar"),
         "-cp", transform_cp, "org.motiquies.patchouliicons.MixinContractTest",
         str(build / "transformed/BookContentsBuilder.class")], "mixin-weaving")
runtime = os.pathsep.join([str(tests), str(classes), cp])
run([str(jdk / "java.exe"), "-cp", runtime, "org.motiquies.patchouliicons.IconContractTest",
     "baseline" if args.baseline else "candidate"], "baseline-contracts" if args.baseline else "candidate-contracts")
# A baseline run must observe the original failure; only a candidate run may pass.
if args.baseline:
    raise SystemExit("Baseline unexpectedly passed")
artifact = build / "motiquies-patchouli-flagged-icons-1.0.0.jar"
with zipfile.ZipFile(artifact, "w", zipfile.ZIP_DEFLATED) as archive:
    # Fixed timestamps keep the candidate archive reproducible.
    license_info = zipfile.ZipInfo("LICENSE", (2026, 11, 16, 0, 0, 0))
    archive.writestr(license_info, (ROOT / "LICENSE").read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    for base in [classes, ROOT / "src/main/resources"]:
        for path in sorted(base.rglob("*")):
            if path.is_file():
                info = zipfile.ZipInfo(path.relative_to(base).as_posix(), (2026, 11, 16, 0, 0, 0))
                archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
# Re-check the read-only input to prove the build did not modify the QA instance.
assert hashlib.sha256(patchouli.read_bytes()).hexdigest() == "579f23933f1db9569f35f7770b9f2b0b6592a9389d7b3411272487bf5c77c98d", "Input changed during build"
receipt = {"input": patchouli.name, "inputSha256": hashlib.sha256(patchouli.read_bytes()).hexdigest(),
           "candidate": str(artifact), "candidateSha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
           "validation": "real dependencies compiled; exact target Mixin weaving; offline boundary contracts; actual client QA outstanding",
           "thirdPartyJarModified": False}
(build / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(json.dumps(receipt, indent=2))
