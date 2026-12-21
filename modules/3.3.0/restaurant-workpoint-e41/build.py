"""Pinned offline compile/weave/selector harness. Never starts Minecraft or changes a game/JAR."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,zipfile
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
ROOT=Path(__file__).resolve().parent;SERVER=Path(os.environ.get('MOTIQUIES_QA_SERVER',str(ROOT.parent/'qa-server330'))).resolve();BUILD=ROOT/'build';BUILD.mkdir(exist_ok=True);JDK=Path(os.environ.get('RESTAURANT_QA_JAVA_HOME','C:/Program Files/Eclipse Adoptium/jdk-21.0.10.7-hotspot'))/'bin'
# Pin the reviewed restaurant artifact before compiling or weaving against it.
JAR=SERVER/'mods/maid_restaurant-0.2.9+motiquies-metadata.1.jar';EXPECTED='abe85b3883185827d18a55e666692a19eb4f9d39ea899407bc61c84190176e36';assert hashlib.sha256(JAR.read_bytes()).hexdigest()==EXPECTED
SDK=SERVER/'libraries/net/neoforged/neoforge/21.1.241/neoforge-21.1.241-server.jar'
# Exclude legacy bundled ASM/Guava/Gson jars so the SDK's reviewed versions win.
libs=sorted(p for p in (SERVER/'libraries').rglob('*.jar') if '/9.3/' not in p.as_posix() and '/guava/20.0/' not in p.as_posix() and '/gson/2.8.9/' not in p.as_posix())
cp=os.pathsep.join(map(str,libs));prodcp=os.pathsep.join(map(str,[SDK,SERVER/'libraries/net/neoforged/neoforge/21.1.241/neoforge-21.1.241-client.jar',*libs,*sorted((SERVER/'mods').glob('*.jar'))]))
def run(args,name,expected=0):
 """Run a subprocess, save its tail log, and assert the expected exit code."""
 r=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace');(BUILD/(name+'.log')).write_text(r.stdout+r.stderr,encoding='utf-8');print((r.stdout+r.stderr)[-4500:],end='');assert r.returncode==expected,(name,r.returncode);return r.stdout+r.stderr
def compile(sources,out,classpath,name):
 """Compile Java sources through a quoted javac argfile and log the run."""
 out.mkdir(exist_ok=True);opts=['--release','21','-proc:none','-encoding','UTF-8','-cp',classpath,'-d',str(out),*map(str,sources)];a=BUILD/(name+'.args');a.write_text('\n'.join('"'+s.replace('\\','/')+'"' for s in opts),encoding='utf-8');run([str(JDK/'javac.exe'),'@'+str(a)],name)
fixtures=BUILD/'fixtures';tests=BUILD/'tests';classes=BUILD/'classes'
compile(sorted((ROOT/'test/fixtures').rglob('*.java')),fixtures,cp,'fixtures-compile')
mode=sys.argv[1] if len(sys.argv)>1 else 'candidate'
if mode=='candidate':compile(sorted((ROOT/'src/main/java').rglob('*.java')),classes,prodcp,'main-compile')
compile(sorted((ROOT/'test/java').rglob('*.java')),tests,os.pathsep.join(map(str,[fixtures,*libs])),'tests-compile')
# Register offline Mixin property/service implementations for weaving without a game process.
services=tests/'META-INF/services';services.mkdir(parents=True,exist_ok=True)
for service,impl in [('IMixinService','OfflineMixinService'),('IGlobalPropertyService','OfflineProperties')]:
 (services/('org.spongepowered.asm.service.'+service)).write_text('org.motiquies.restaurantworkpoint.'+impl+'\n',encoding='utf-8')
runcp=os.pathsep.join(map(str,[fixtures,tests,classes,ROOT/'src/main/resources',JAR,*libs]))
java=[str(JDK/'java.exe'),'-Dfile.encoding=UTF-8','-Drestaurant.jar='+str(JAR),'-Dminecraft.jar='+os.pathsep.join(map(str,[SDK,SERVER/'libraries/net/minecraft/server/1.21.1-20240808.144430/server-1.21.1-20240808.144430-srg.jar'])),'-Dmixin.debug.countInjections=true','-cp',runcp]
if mode=='baseline':
 # Baseline mode expects the selector contract to fail against the original implementation.
 s=run([*java,'org.motiquies.restaurantworkpoint.StockpotSelectionTest','baseline'],'selector-RED',1);assert 'nearest occupied must skip' in s and 'PINNED ORIGINAL checks=' in s;raise SystemExit(0)
run([*java,'org.motiquies.restaurantworkpoint.MixinWeaveTest',str(BUILD/'transformed')],'mixin-weave')
run([*java,'org.motiquies.restaurantworkpoint.StockpotSelectionTest','candidate',str(BUILD/'transformed')],'selector-GREEN')
artifact=BUILD/'motiquies-restaurant-workpoint-1.0.0.jar'
with zipfile.ZipFile(artifact,'w',zipfile.ZIP_DEFLATED) as z:
 # Fixed timestamps keep the candidate archive byte-reproducible.
 for root in [classes,ROOT/'src/main/resources']:
  for p in sorted(root.rglob('*')):
   if p.is_file():z.writestr(zipfile.ZipInfo(p.relative_to(root).as_posix(),(2026,11,16,0,0,0)),p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
# Receipt distinguishes offline validation from actual game acceptance.
receipt={'officialRestaurantSha256':EXPECTED,'artifact':str(artifact),'artifactSha256':hashlib.sha256(artifact.read_bytes()).hexdigest(),'offlineMixinWeave':True,'offlineSelectorContracts':True,'gameStarted':False,'installed':False,'actualAcceptance':False,'releaseEligible':False}
(BUILD/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps(receipt,indent=2))
