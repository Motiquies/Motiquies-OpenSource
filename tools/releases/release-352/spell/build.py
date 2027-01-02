"""Compile the independent NeoForge spell trigger guard or the separate offline QA fixture."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess as sp,sys,tempfile,zipfile,shutil
ROOT=Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def check(p,expected):
    if p.is_file() and not p.is_symlink() and sha(p)==expected:return p
    raise ValueError('Unknown or absent dependency '+p.name)
def fw(file):
    return ''.join(file.read_text('utf8').splitlines(keepends=True)).replace('\r\n','\n').encode('utf8')
def make(sdk,mods,out,qa=False):
    pin=json.loads((ROOT/'inputs.lock.json').read_text('utf8'))
    cp=[check(sdk/k,v) for k,v in sorted(pin['sdk'].items())]
    extra=[check(mods/k,v) for k,v in sorted(pin['mods'].items())]
    with zipfile.ZipFile(next(j for j in extra if j.name.startswith('c6c-'))) as z:
        if hashlib.sha256(z.read('org/huahua/pr/Content/TriggerSpell.class')).hexdigest()!=pin['trigger']:
            raise ValueError('Unsupported C6C trigger class')
    src=ROOT/('qa' if qa else 'src')
    jdk=Path(os.environ.get('JAVA_HOME','.'))/'bin'/('javac.exe' if os.name=='nt' else 'javac')
    if not jdk.is_file():jdk=shutil.which('javac')
    if not jdk or not sp.check_output([jdk,'-version'],text=True).strip().startswith('javac 21.'):
        raise SystemExit('Use JDK 21 on PATH')
    if qa:out=out/'qa-only'
    out.mkdir(parents=True,exist_ok=True)
    name='local-spell-fixture.jar' if qa else 'motiquies-spell-guard-0.1.0.jar'
    file=out/name
    with tempfile.TemporaryDirectory() as temp:
        classes=Path(temp)/'classes'
        classes.mkdir()
        args=[jdk,'-J-Xmx512m','-encoding','UTF-8','--release','21','-proc:none','-g:source,lines','-cp',os.pathsep.join(map(str,cp+extra)),'-d',str(classes),*map(str,sorted(src.rglob('*.java')))]
        sp.run(args,check=True)
        collection={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
        if qa: collection['META-INF/neoforge.mods.toml']=fw(src/'fixture.toml')
        else:
            collection.update({p.relative_to(ROOT/'resources').as_posix():fw(p) for p in (ROOT/'resources').rglob('*') if p.is_file()})
            collection['LICENSE']=fw(ROOT/'LICENSE')
        tmp=file.with_suffix('.building')
        with zipfile.ZipFile(tmp,'w') as outjar:
            for path,data in sorted(collection.items()):
                i=zipfile.ZipInfo(path,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16
                outjar.writestr(i,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
        tmp.replace(file)
    print('Built',name,sha(file))
    return file
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--sdk',type=Path,required=True);p.add_argument('--mods',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--qa',action='store_true')
    args=p.parse_args()
    make(**vars(args))
