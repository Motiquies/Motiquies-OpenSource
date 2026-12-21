"""Compile Mobile Lite against local libraries, run its tests, and package the client JAR."""
from pathlib import Path
import hashlib,zipfile,subprocess,os,json,ctypes,time,sys
r=Path(__file__).resolve().parent
w=r.parent
java=Path('C:/Program Files/Eclipse Adoptium/jdk-21.0.10.7-hotspot/bin')
cd=w/'mechanomania-upstream-20261128/motiquies-3.4.0-client-loader/libraries'
sd=w/'synaxis-20261205/minimal/server/libraries'
menu=w/'rc3-pack-1213/build/motiquies-menus-0.2.7.jar'
cp=[menu]+[cd/f'net/neoforged/neoforge/21.1.248/neoforge-21.1.248-{x}.jar' for x in ('client','universal')]+[cd/'net/minecraft/client/1.21.1-20240808.144430/client-1.21.1-20240808.144430-srg.jar']+list(sd.rglob('*.jar'))
mods=w/'rc3-update-1213/web-only-qa/final-071006/isolated-client/client/mods'
cp.extend([next(mods.glob('DistantHorizons-3.2.0-*.jar')),next(mods.glob('iris-neoforge-*.jar'))])
cp.extend(cd.rglob('sponge-mixin*.jar'))
assert all(f.exists() for f in cp)
# Build artifacts stay inside the module directory.
for a in ['build','dist']:(r/a).mkdir(exist_ok=True)
def ready():
 """Return whether free physical and commit memory can support another javac run."""
 x=(ctypes.c_ulonglong*8)();x[0]=64
 assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(x))
 print('free MiB (physical,commit)',x[2]>>20,x[4]>>20,flush=True)
 return min(x[2],x[4])>>20>=1420
def compile(src,dst,paths):
 """Write a javac argfile, check memory headroom, and compile the Java sources."""
 args=['--release','21','-encoding','UTF-8','-proc:none','-classpath',os.pathsep.join(f.as_posix() for f in paths),'-d',dst.as_posix()]+[f.as_posix() for f in src.glob('*.java')]
 p=r/'build'/(src.name+'.args');p.write_text('\n'.join('"'+s+'"' for s in args),'utf8')
 assert ready()
 subprocess.run([java/'javac.exe','-J-Xmx256m','-J-XX:ActiveProcessorCount=1','-J-Duser.language=en','@'+str(p)],check=True)
classes=r/'build/classes'
compile(r/'src',classes,cp)
# Test sources are optional; omit them for source-only packaging runs.
if not (r/'test').exists():sys.exit()
compile(r/'test',r/'build/tests',[classes])
subprocess.run([java/'java.exe','-Xmx64m','-XX:ActiveProcessorCount=1','-ea','-cp',os.pathsep.join(str(r/'build'/d) for d in ['classes','tests']),'org.motiquies.mobilelite.LiteTest'],cwd=r/'build',check=True)
jar=r/'dist/motiquies-mobile-lite-0.3.1.jar'
with zipfile.ZipFile(jar,'w',compression=8) as z:
 for f in classes.rglob('*.class'):
  assert 'test' not in f.name.lower()
  z.write(f,f.relative_to(classes))
 z.writestr('META-INF/neoforge.mods.toml','''modLoader="javafml"
loaderVersion="[4,)"
license="All Rights Reserved"
[[mods]]
modId="motiquies_mobile_lite"
version="0.3.1"
displayName="Motiquies Mobile Lite"
[[mixins]]
config="motiquies-mobile-lite.mixins.json"
[[dependencies.motiquies_mobile_lite]]
modId="minecraft"
type="required"
versionRange="[1.21.1,1.21.2)"
ordering="NONE"
side="CLIENT"
[[dependencies.motiquies_mobile_lite]]
modId="motiquies_menus"
type="required"
versionRange="[0.2.7,)"
ordering="AFTER"
side="CLIENT"
''')
 z.writestr('motiquies-mobile-lite.mixins.json',json.dumps(dict(required=True,package="org.motiquies.mobilelite.mixin",compatibilityLevel="JAVA_21",minVersion="0.8",client=["AutoDhMixin","MapRefreshMixin"])))
with zipfile.ZipFile(jar) as z:
 # Fail if the archive is corrupt or leaks unrelated integration/key references into this module.
 assert not z.testzip()
 assert not any(b'motiquies.mapsync' in z.read(f) or b'DistantHorizons' in z.read(f) or b'keyMappings' in z.read(f) for f in z.namelist() if f.endswith('.class'))
proof=dict(jar=jar.name,sha256=hashlib.sha256(jar.read_bytes()).hexdigest(),bytes=jar.stat().st_size,source={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (r/'src').glob('*.java')},runtimeGame=False)
(r/'verification.json').write_text(json.dumps(proof,indent=2),'utf8')
print(proof)
