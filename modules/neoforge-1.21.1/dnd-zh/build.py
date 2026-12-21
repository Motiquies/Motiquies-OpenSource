"""Rebuild with Python 3.11+, javac 21 and a local Sponge Mixin JAR. No mod assets copied."""
import json,hashlib,sys,subprocess,tempfile,zipfile
from pathlib import Path
src=Path(__file__).resolve().parent
version='1.0.0'
def pack(path,entries):
 with zipfile.ZipFile(path,'w') as archive:
  for file,data in sorted(entries.items()):
   archive.writestr(zipfile.ZipInfo(file),data)
 print(path.name,hashlib.sha256(path.read_bytes()).hexdigest())
def js(obj):
 return (json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode()
def build(javac,sdk,mod,out):
 out.mkdir(exist_ok=True,parents=True)
 assert hashlib.sha256(mod.read_bytes()).hexdigest()=='d3f7f2384e8327c81671f2d48df15a0bba98ef04b727a430079cfc9145a7a379'
 with zipfile.ZipFile(mod)as jar:
  en=json.loads(jar.read('assets/dndesires/lang/en_us.json'))
 lang=json.loads((src/'zh_cn.json').read_bytes())
 shared={'item.create.package','item.create.rare_package'}
 assert len(en)==130 and set(en)-set(lang)==shared
 assert not shared.intersection(lang) and all(v and v.strip()==v for v in lang.values())
 assets={'assets/dndesires/lang/zh_cn.json':js(lang),'pack.mcmeta':js(dict(pack=dict(pack_format=34,description='Motiquies · 机械动力：梦想与欲望 简体中文')))}
 pack(out/f'DnDesires-zh_CN-{version}.zip',assets)
 # A client-only mixin handles JEI name lookup. No common/server entry point.
 with tempfile.TemporaryDirectory() as tmp:
  subprocess.run([javac,'-proc:none','--release','21','-g:none','-encoding','UTF-8','-classpath',str(sdk/'*'),'-d',tmp,src/'JeiModName.java'],check=True)
  files={f.relative_to(tmp).as_posix():f.read_bytes() for f in Path(tmp).rglob('*.class')}
 meta=f'''modLoader="lowcodefml"
loaderVersion="[1,)"
license="MIT"
[[mods]]
modId="motiquies_dnd_zh"
version="{version}"
displayName="Motiquies | Dreams n' Desires (简体中文)"
[[mixins]]
config="motiquies_dnd_zh.mixins.json"
[[dependencies.motiquies_dnd_zh]]
modId="dndesires"
type="required"
versionRange="[2.3a-BETA]"
ordering="AFTER"
side="CLIENT"
'''
 files['META-INF/neoforge.mods.toml']=meta.encode()
 files['motiquies_dnd_zh.mixins.json']=js(dict(required=False,minVersion='0.8',package='moe.yuchan.motiquies.dndzh',compatibilityLevel='JAVA_21',client=['JeiModName']))
 pack(out/f'motiquies-dnd-zh-{version}.jar',{**files,**assets})
if __name__=='__main__':
 build(*(Path(x).resolve() for x in sys.argv[1:]))
