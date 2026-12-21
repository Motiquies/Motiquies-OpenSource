"""Build a standalone client-only candidate; upstream inputs are read-only."""
from pathlib import Path
import hashlib,json,subprocess,os,zipfile
P=Path(__file__).resolve().parent;R=P.parents[3];B=P/'build';B.mkdir(exist_ok=True)
J=Path('C:/Program Files/Eclipse Adoptium/jdk-21.0.10.7-hotspot/bin')
C=R/'work/release-3.3.0/qa-client330/game';S=R/'work/release-3.3.0/qa-server330'
sha=lambda b:hashlib.sha256(b).hexdigest()
mods=[next((C/'mods').glob(g)) for g in ('DistantHorizons*.jar','iris*.jar')]
inputs=[{'path':str(f),'sha256':sha(f.read_bytes())} for f in mods]
# Verify the installed Distant Horizons and Iris builds are the locked upstream inputs.
assert [i['sha256'] for i in inputs]==['d6a7a963f794501678113e2545d8b25c90e123ef6b9256bb5716907d059e1ef5','b90dbbe951f074df7a299d61f0aebe6a897924e56250e94c80231c6ae117b254'],'Pinned upstream input changed'
# First prove the harness fails on the original bytecode (red), then passes on the candidate (green).
for mode in ('red','green'):
 r=subprocess.run(['python',str(P/'test_b10.py'),mode],capture_output=True,text=True,encoding='utf-8');assert r.returncode==0,r.stdout+r.stderr;print(r.stdout.strip())
deps=list((S/'libraries').rglob('*.jar'))+list((C/'libraries').rglob('*.jar'))+mods
classes=B/'production-classes';classes.mkdir(exist_ok=True)
args=['--release','21','-proc:none','-encoding','UTF-8','-cp',os.pathsep.join(map(str,deps)),'-d',str(classes),*map(str,(P/'src').rglob('*.java'))]
argfile=B/'javac.args';argfile.write_text('\n'.join('"'+a.replace('\\','/')+'"' for a in args),encoding='utf-8')
r=subprocess.run([str(J/'javac.exe'),'@'+str(argfile)],capture_output=True,text=True,encoding='utf-8',errors='replace');(B/'compile.log').write_text(r.stdout+r.stderr,encoding='utf-8');assert r.returncode==0,r.stdout+r.stderr
# Re-run the harness against the actual production-compiled Mixin class.
r=subprocess.run(['python',str(P/'test_b10.py'),'green','production'],capture_output=True,text=True,encoding='utf-8');assert r.returncode==0,r.stdout+r.stderr;print('Actual production-compiled class:',r.stdout.strip())
res=P/'resources';(res/'META-INF').mkdir(parents=True,exist_ok=True)
# Mixin config is client-only and requires one injection per target.
(res/'motiquies-shader-compat.mixins.json').write_text(json.dumps({'required':True,'minVersion':'0.8.7','package':'org.motiquies.shadercompat.mixin','compatibilityLevel':'JAVA_21','client':['DhPassSelectionMixin'],'injectors':{'defaultRequire':1}},indent=2)+'\n')
toml='''modLoader="javafml"
loaderVersion="[4,)"
license="MIT"
[[mods]]
modId="motiquies_shader_compat"
version="0.0.1"
displayName="Motiquies DH Pass Synchronization Candidate"
displayTest="IGNORE_SERVER_VERSION"
description="Pinned client-only B10 lifecycle candidate; runtime acceptance pending."
[[mixins]]
config="motiquies-shader-compat.mixins.json"
'''
# Platform gates: the candidate is client-only and requires the pinned Minecraft, NeoForge, Iris, and DH versions.
for mod,v in [('minecraft','[1.21.1]'),('neoforge','[21.1.241]'),('iris','[1.8.13-snapshot+mc1.21.1-local]'),('distanthorizons','[3.2.0-b]')]:
 toml+=f'[[dependencies.motiquies_shader_compat]]\nmodId="{mod}"\ntype="required"\nversionRange="{v}"\nordering="AFTER"\nside="CLIENT"\n'
(res/'META-INF/neoforge.mods.toml').write_text(toml,encoding='utf-8')
(res/'LICENSE-Motiquies.txt').write_bytes((P/'LICENSE-Motiquies.txt').read_bytes())
dest=B/'motiquies-shader-compat-b10-0.0.1.jar'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as out:
 # Fixed timestamps keep the candidate archive reproducible.
 for folder in (classes,res):
  for f in sorted(folder.rglob('*')):
   if f.is_file():
    info=zipfile.ZipInfo(f.relative_to(folder).as_posix(),(2026,11,15,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;out.writestr(info,f.read_bytes())
receipt={'inputs':inputs,'source_files':{f.relative_to(P).as_posix():sha(f.read_bytes()) for f in (P/'src').rglob('*.java')},'candidate':{'path':str(dest),'sha256':sha(dest.read_bytes()),'bytes':dest.stat().st_size},'verified':['real installed DH selection instructions RED','candidate handler boundary GREEN','compile against installed libraries','actual production-compiled callback class against boundary fixtures'],'not_verified':['Mixin weaving','real game switching/joining','GPU behavior/performance','all historical B10 events share this cause']}
(B/'b10-receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps(receipt,indent=2))
