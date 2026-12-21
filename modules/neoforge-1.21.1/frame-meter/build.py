"""Compile the frame-meter Mixins against the SDK and write a reproducible client JAR."""
from pathlib import Path
import sys,subprocess,zipfile,json,hashlib,tempfile,re
root=Path(__file__).resolve().parent
sdk=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
javac=sys.argv[3] if len(sys.argv)>3 else 'javac'
out.mkdir(exist_ok=True,parents=True)
def digest(path):
 """Return the lowercase SHA-256 hex digest of a file's bytes."""
 return hashlib.sha256(path.read_bytes()).hexdigest()
files=sorted(sdk.glob('*.jar'))+[Path(sys.argv[4]).resolve()]
lock=root/'sdk.lock.json'
if lock.exists():
 # Verify every pinned SDK input and keep only the locked jars in lock order.
 for name,expected in json.loads(lock.read_text('utf8')).items():assert digest(next(x for x in files if x.name==name))==expected
 files=[next(x for x in files if x.name==n) for n in json.loads(lock.read_text('utf8'))]
jar=out/'motiquies-meter-0.2.0.jar'
with tempfile.TemporaryDirectory(dir=out)as t:
 import os
 subprocess.run([javac,'--release','21','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(map(str,files)),'-d',t,*sorted(root.glob('*.java'))],check=True)
 # Fixed timestamps keep the archive digest reproducible.
 def add(name,b):
  """Write one JAR entry with a fixed timestamp and deflate compression."""
  z.writestr(zipfile.ZipInfo(name,(2026,12,19,0,0,0)),b,compress_type=zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(jar,'w') as z:
  add('META-INF/neoforge.mods.toml','modLoader="javafml"\nloaderVersion="[4,)"\nlicense="MIT"\n[[mods]]\nmodId="motiquies_meter"\nversion="0.2.0"\ndisplayName="Motiquies Frame Meter"\n[[mixins]]\nconfig="motiquies_meter.mixins.json"\n')
  # Declare each abstract Boundaries inner class as a client Mixin.
  mix=re.findall(r'abstract class (\w+)',(root/'Boundaries.java').read_text('utf8'))
  add('motiquies_meter.mixins.json',json.dumps(dict(required=True,package='moe.motiquies.meter.mix',compatibilityLevel='JAVA_21',client=mix,injectors={'defaultRequire':1})))
  for p in sorted(Path(t).rglob('*.class')):add(p.relative_to(t).as_posix(),p.read_bytes())
 print(digest(jar))

