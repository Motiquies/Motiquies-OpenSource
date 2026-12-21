"""Compile the cart-replant Mixin and package it with deterministic ZIP metadata."""
from pathlib import Path
import zipfile,hashlib,subprocess,json,sys
d=Path(__file__).resolve().parent
out=d/'classes'
# Server SDK classpath is supplied by the caller; optional third argument overrides javac.
cp=sys.argv[1]
subprocess.run([sys.argv[2] if len(sys.argv)>2 else 'javac','-J-Xmx256m','--release','21','-encoding','UTF-8','-proc:none','-cp',cp,'-d',out,d/'ReplantMixin.java'],check=True,timeout=60)
jar=d/'motiquies-cart-replant-0.1.0.jar'
with zipfile.ZipFile(jar,'w',compression=8)as z:
 # Fixed timestamp and deflate compression keep the JAR digest reproducible.
 def add(k,b):
  """Write one archive entry with a fixed timestamp and deflate compression."""
  z.writestr(zipfile.ZipInfo(k,(2026,12,16,0,0,0)),b,compress_type=8)
 add('META-INF/neoforge.mods.toml','''modLoader="javafml"
loaderVersion="[4,)"
license="All Rights Reserved"
[[mods]]
modId="motiquies_cart_replant"
version="0.1.0"
displayName="Motiquies Cart Replant"
[[mixins]]
config="motiquies-cart-replant.mixins.json"
[[dependencies.motiquies_cart_replant]]
modId="create"
type="required"
versionRange="[6.0.10,6.0.11)"
ordering="AFTER"
side="SERVER"
[[dependencies.motiquies_cart_replant]]
modId="xiyuslogin"
type="required"
versionRange="[1.4-migration6]"
ordering="AFTER"
side="SERVER"
''')
 add('motiquies-cart-replant.mixins.json',json.dumps(dict(required=True,package='moe.motiquies.replant.mixin',compatibilityLevel='JAVA_21',minVersion='0.8',server=['ReplantMixin'])))
 name='moe/motiquies/replant/mixin/ReplantMixin.class'
 add(name,(out/name).read_bytes())
print(hashlib.sha256(jar.read_bytes()).hexdigest())
