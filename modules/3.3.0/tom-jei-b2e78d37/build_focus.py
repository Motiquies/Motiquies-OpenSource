"""Focused offline event-chain regression. Never starts or attaches to Minecraft."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,tempfile

ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--qa-root',required=True,type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--transformed',type=Path);p.add_argument('--classes',type=Path);p.add_argument('--baseline',action='store_true');a=p.parse_args()
OUT=a.output.resolve();OUT.mkdir(parents=True,exist_ok=True);RUN=Path(tempfile.mkdtemp(prefix='focus-',dir=OUT))
QA=a.qa_root.resolve();LIBS=QA/'original/.minecraft/libraries'
TOM=QA/'game/mods/toms_storage-neoforge-1.21.1-2.4.1-perf5.2.jar';JEI=QA/'game/mods/jei-1.21.1-neoforge-19.44.0.403.jar'
MC=QA.parent/'qa-server330/libraries/net/neoforged/neoforge/21.1.241/neoforge-21.1.241-client.jar'
PINS={TOM:'35851f83707f11afa52113f8424e3c99c1d67ebc1e2f76b8ea938dc7be6ab740',JEI:'31890ccbaf93cf90e2816b8f7cfb5a1340fe20bd8a1680a84e0050f7e07769bd',MC:'8e3563a078289f0f07ee6f87f1c8651294387639c8355983ee207cb753f08b7f'}
# Verify pinned Tom, JEI, and patched Minecraft client jars before and after the run.
for file,digest in PINS.items():assert hashlib.sha256(file.read_bytes()).hexdigest()==digest
JDK=Path(os.environ.get('TOM_JEI_JAVA_HOME','C:/Program Files/Eclipse Adoptium/jdk-21.0.10.7-hotspot'))/'bin'
# Exclude bundled ASM 9.3 so the newer SDK ASM/Mixin classes are used.
deps=[TOM,JEI,*sorted(f for f in LIBS.rglob('*.jar') if not('/org/ow2/asm/' in f.as_posix() and '/9.3/' in f.as_posix()))]
CP=os.pathsep.join(map(str,([a.classes.resolve()] if a.classes else [])+deps))
def run(command,name):
    """Run a command, save combined output to a log under OUT, and return its exit code."""
    r=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',errors='replace');(OUT/(name+'.log')).write_text(r.stdout+r.stderr,encoding='utf-8');print(r.stdout+r.stderr,end='');return r.returncode
tests=RUN/'tests';tests.mkdir()
options=['--release','21','-encoding','UTF-8','-proc:none','-cp',CP,'-d',str(tests),*map(str,sorted((ROOT/'focus-test').rglob('*.java')))]
argfile=RUN/'compile.args';argfile.write_text('\n'.join('"'+s.replace('\\','/')+'"' for s in options),encoding='utf-8')
status=run([str(JDK/'javac.exe'),'@'+str(argfile)],'focus-compile')
if status:raise SystemExit(status)
cmd=[str(JDK/'java.exe'),'-Dtom.original.jar='+str(TOM),'-Dtom.jei.jar='+str(JEI),'-Dtom.patched.minecraft.jar='+str(MC)]
if a.transformed:cmd+=['-Dtom.transformed.dir='+str(a.transformed.resolve())]
# Run the focused event-contract test in baseline or candidate mode.
status=run(cmd+['-cp',os.pathsep.join([str(tests),CP]),'org.motiquies.tomjei.FocusEventContractTest','baseline' if a.baseline else 'candidate'],'focus-baseline' if a.baseline else 'focus-candidate')
for file,digest in PINS.items():assert hashlib.sha256(file.read_bytes()).hexdigest()==digest
(OUT/'focus-inputs.json').write_text(json.dumps({**{str(f):d for f,d in PINS.items()},str(MC):hashlib.sha256(MC.read_bytes()).hexdigest()},indent=2))
raise SystemExit(status)
