"""Offline source build and exact-bytecode contracts; no game, instance edits or downloads."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile

sys.stdout.reconfigure(encoding="utf-8",errors="replace")
ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("--qa-root",required=True,type=Path)
parser.add_argument("--output",required=True,type=Path)
parser.add_argument("--baseline",action="store_true")
args=parser.parse_args()
BUILD=args.output.resolve();BUILD.mkdir(parents=True,exist_ok=True)
RUN=Path(tempfile.mkdtemp(prefix="run-",dir=BUILD))
QA=args.qa_root.resolve();LIBS=QA/"original/.minecraft/libraries"
PATCHOULI=QA/"game/mods/Patchouli-1.21.1-92-NEOFORGE.jar"
JEI=QA/"game/mods/jei-1.21.1-neoforge-19.44.0.403.jar"
PINS={PATCHOULI:"579f23933f1db9569f35f7770b9f2b0b6592a9389d7b3411272487bf5c77c98d",JEI:"31890ccbaf93cf90e2816b8f7cfb5a1340fe20bd8a1680a84e0050f7e07769bd"}
# Verify both pinned input jars' SHA-256 hashes before compiling against them.
for path,digest in PINS.items():assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,(path,"Unsupported input")
JDK=Path(os.environ.get("PATCHOULI_KEYS_JAVA_HOME","C:/Program Files/Eclipse Adoptium/jdk-21.0.10.7-hotspot"))/"bin"
# Exclude bundled ASM 9.3 so the newer SDK ASM/Mixin dependencies are used.
deps=[PATCHOULI,JEI,*sorted(p for p in LIBS.rglob("*.jar") if not("/org/ow2/asm/" in p.as_posix() and "/9.3/" in p.as_posix()))]
CP=os.pathsep.join(map(str,deps))

def run(command,name):
    """Run a command, save combined output to a log under the build directory, and fail on nonzero exit."""
    result=subprocess.run(command,capture_output=True,text=True,encoding="utf-8",errors="replace")
    (BUILD/(name+".log")).write_text(result.stdout+result.stderr,encoding="utf-8")
    print(result.stdout+result.stderr,end="")
    if result.returncode:raise SystemExit(result.returncode)

def compile_java(files,output,name,cp=CP):
    """Compile Java sources through a quoted javac argfile and record a log."""
    output.mkdir(parents=True)
    options=["--release","21","-encoding","UTF-8","-proc:none","-cp",cp,"-d",str(output),*map(str,files)]
    argfile=RUN/(name+".args");argfile.write_text("\n".join('"'+s.replace("\\","/")+'"' for s in options),encoding="utf-8")
    run([str(JDK/"javac.exe"),"@"+str(argfile)],name)

classes=RUN/"classes"
if not args.baseline:
    compile_java(sorted((ROOT/"src/main/java").rglob("*.java")),classes,"compile-production")
tests=RUN/"tests"
test_files=sorted((ROOT/"test").rglob("*.java"))
# Baseline mode compiles only the minimal original-contract fixtures.
if args.baseline:test_files=[p for p in test_files if p.name in ("BookKeyContractTest.java","ItemStack.java","AccessorKeyMapping.java")]
compile_java(test_files,tests,"compile-tests",os.pathsep.join([str(classes),CP]))
transformed=RUN/"transformed"
if not args.baseline:
    # Register offline Mixin services for deterministic weaving without a game process.
    services=tests/"META-INF/services";services.mkdir(parents=True)
    (services/"org.spongepowered.asm.service.IMixinService").write_text("org.motiquies.patchoulijeikeys.OfflineMixinService\n")
    (services/"org.spongepowered.asm.service.IGlobalPropertyService").write_text("org.motiquies.patchoulijeikeys.OfflineProperties\n")
    mixin_cp=os.pathsep.join([str(tests),str(classes),str(ROOT/"src/main/resources"),CP])
    minecraft=LIBS/"net/minecraft/client/1.21.1-20240808.144430/client-1.21.1-20240808.144430-srg.jar"
    base=[str(JDK/"java.exe"),"-Dpatchouli.original.jar="+str(PATCHOULI),"-Dpatchouli.minecraft.jar="+str(minecraft)]
    # Weave both the normal JEI-present path and the JEI-absent optional path.
    run(base+["-cp",mixin_cp,"org.motiquies.patchoulijeikeys.MixinContractTest",str(transformed)],"mixin-weaving")
    run(base+["-Djei.absent=true","-cp",mixin_cp,"org.motiquies.patchoulijeikeys.MixinContractTest",str(transformed),"absent"],"absent-jei-weaving")
    run([str(JDK/"java.exe"),"-cp",os.pathsep.join([str(tests),str(classes),CP]),"org.motiquies.patchoulijeikeys.OptionalJeiContractTest"],"optional-jei-contracts")
runtime=os.pathsep.join([str(tests),str(transformed),str(classes),CP])
run([str(JDK/"java.exe"),"-cp",runtime,"org.motiquies.patchoulijeikeys.BookKeyContractTest"],"baseline-contracts" if args.baseline else "candidate-contracts")
# A baseline run must observe the original failure; only a candidate run may pass.
if args.baseline:raise SystemExit("Baseline unexpectedly passed")
artifact=BUILD/"motiquies-patchouli-jei-keys-1.0.0.jar"
with zipfile.ZipFile(artifact,"w",zipfile.ZIP_DEFLATED) as out:
    # Fixed timestamps keep the candidate archive reproducible.
    info=zipfile.ZipInfo("LICENSE",(2026,11,16,0,0,0));out.writestr(info,(ROOT/"LICENSE").read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    for base in [classes,ROOT/"src/main/resources"]:
        for file in sorted(base.rglob("*")):
            if file.is_file():
                info=zipfile.ZipInfo(file.relative_to(base).as_posix(),(2026,11,16,0,0,0));out.writestr(info,file.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(artifact) as check:
    assert check.testzip() is None
    # Ensure no third-party or test-fixture classes were bundled into the mod jar.
    assert not any(name.startswith(("net/","mezz/","vazkii/","com/mojang/","org/spongepowered/")) for name in check.namelist()),"Third-party or fixture classes were packaged"
# Re-check the read-only inputs to prove the build did not modify the QA instance.
for path,digest in PINS.items():assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,"Read-only input changed"
receipt={"releaseEligible":False,"inputJars":{path.name:digest for path,digest in PINS.items()},"candidate":str(artifact),
         "candidateSha256":hashlib.sha256(artifact.read_bytes()).hexdigest(),"changedOriginalMethods":["PatchouliJeiPlugin.handleRecipeKeybind"],
         "addedLifecycleHook":"PatchouliJeiPlugin.onRuntimeUnavailable","startupWarningUnchanged":True,
         "tests":{"exactMixinWeaving":True,"absentJeiNoWeave":True,"originalAndTransformedHandlerExecution":True,
                  "realJeiApiInterfaces":True,"actualMinecraftInputKeyConversion":True,"realGameRegistriesOrScreens":False},
         "actualGameExecuted":False,"instanceChanged":False,"thirdPartyClassesBundled":False}
(BUILD/"receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
print(json.dumps(receipt,indent=2))
