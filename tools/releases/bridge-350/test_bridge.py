"""Test the signed candidate outside any real instance. See README for inputs."""
from build_bridge import *
from pathlib import Path as P
import re, shutil, time, uuid, concurrent.futures
if not __debug__:raise SystemExit("Assertions must be enabled")
opts=json.loads(P(os.environ["MQ_BRIDGE_QA"]).read_bytes())
jdk=P(opts['jdk'])
java=jdk/('java.exe' if os.name=='nt' else 'java')
release=P(opts['release'])
out=outside(opts['out'])
candidate=out/'candidate'
dist=out/'build'
old=P(opts['old'])
final=P(opts['full'])
addons=P(opts['extras'])
base=out/'input343'
feeds=out/'isolated'
oldmenu='dd8fbdbb9923fe0d55a8c480efa43dbfa228266b51cb8c0908829da197ab109b'
legacy='4a6fabcbbc91c1292cfe5c42e63edb2028c222eaf78dd93a569bb8181d257be9'
doll='kaleidoscopedoll-1.4.2-neoforge+mc1.21.1.jar'
private={
 'options.txt':b'lang:zh_cn\nrenderDistance:7\nkey_key.attack:key.mouse.left\n',
 'config/jei/bookmarks.ini':b'test-jei-state\n', 'saves/demo/sample':b'world-marker',
 'xaero/map/sample':b'waypoint sample', 'screenshots/example.png':b'example',
 'config/mineastr-client.toml':b'custom123', 'servers.dat':b'sample only',
 'resourcepacks/user.zip':b'resource-pack', 'shaderpacks/user.zip':b'shader-test',
 'config/motiquies-auto-update.txt':b'on\n'}
def digest(path):
    if not path.exists():return '-'
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def read(root,part):
    f=root/'.motiquies-update'/part
    return f.read_text(encoding='utf8').strip() if f.exists() else None
def write(root,name,b):
    f=root/name
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_bytes(b if isinstance(b,bytes) else b.encode())
def run(args,wd=HERE,timeout=200):
    p=subprocess.run(args,cwd=wd,capture_output=True,timeout=timeout,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    output=(p.stdout+p.stderr).decode('utf8','replace')
    if p.returncode:raise RuntimeError(output[-1400:])
    return output
def setup():
    assert digest(old)==LOCK['tests']['old'] and digest(final)==LOCK['tests']['full']
    for n,h in LOCK['tests']['extras'].items():assert digest(addons/n)==h
    for n,h in INPUTS.items():assert digest(release/'approved'/n)==h
    for n,h in LOCK['issued'].items():assert digest(dist/n)==h
    assert digest(candidate/('Motiquies-'+BRIDGE+'-CurseForge.zip'))==LOCK['issued']['Motiquies-'+BRIDGE+'-CurseForge.zip']
    feeds.mkdir(parents=True,exist_ok=True)
    for path in [release/'approved'/('Motiquies-engine-'+ENGINE+'.bin'),release/'approved'/'Motiquies-3.5.0-CurseForge.zip',
            release/'approved'/'Motiquies-3.5.0-update.txt',addons/doll,candidate/('Motiquies-'+BRIDGE+'-CurseForge.zip'),
            *(candidate/f'Motiquies-{v}-update.txt' for v in ['3.4.3','3.4.4',BRIDGE])]:
        shutil.copyfile(path,feeds/path.name)
    assert digest(feeds/doll)=='f802743a879892b7d62210e43a1f25f46e7f4f94852ff1b531d8affb23da2951'
    run([jdk/'javac','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(str(dist/P(n).name) for n in (UP,MENU)),
         '-d',out/'qabin',*sorted((HERE/'qa').glob('*.java'))])
    with zipfile.ZipFile(out/'qa.jar','w') as z:
        for p in (out/'qabin').rglob('*.class'):z.write(p,p.relative_to(out/'qabin').as_posix())
    for v in [BRIDGE,FINAL]:
        s=(HERE/'menus'/'UpdateConfirmation.java').read_text(encoding='utf8')
        core=re.findall(r'Map.entry\("([^"]+)","([^"]+)"\)',s)
        if v==FINAL:core=list(LOCK['tests']['finalCore'].items())
        assert len(core)>=13
        write(out,v+'.tsv',''.join(a+'\t'+b+'\n' for a,b in core))
    if not (base/'qa-only').is_file():
        assert not base.exists()
        base.mkdir()
        with zipfile.ZipFile(old) as z:
            for n in z.namelist():
                if n.startswith('overrides/') and not n.endswith('/'):
                    fp=n[10:]
                    assert (base/fp).resolve().is_relative_to(base) and not (base/fp).exists()
                    write(base,fp,z.read(n))
        for jar in (addons/n for n in LOCK['tests']['extras'] if n.startswith('DnDesires')):
            if not (base/'mods'/jar.name).is_file():shutil.copyfile(jar,base/'mods'/jar.name)
        for path,data in private.items():write(base,path,data)
        assert read(base,'current')=='3.4.3' and digest(base/UP)==legacy and digest(base/MENU)==oldmenu
        write(base,'qa-only','synthetic')
    if not (out/'final.json').is_file():
        with zipfile.ZipFile(final) as z:
            data={n[10:]:sha(z.read(n)) for n in z.namelist() if n.startswith('overrides/mods/') and n.endswith('.jar')}
        assert len(data)>300 and data[UP]==BASE_UPDATER
        write(out,'final.json',json.dumps(data,indent=2))
    print('setup ok',len(list((base/'mods').glob('*.jar'))),flush=True)
def fresh(scenario,ver='3.4.3',modern=False):
    work=out/('qa-'+scenario+'-'+uuid.uuid4().hex[:7])
    work.mkdir()
    for f in base.rglob('*'):
        if not f.is_file():continue
        rel=f.relative_to(base)
        dest=work/rel; dest.parent.mkdir(parents=True,exist_ok=True)
        if rel.parts[0]=='mods' and rel.as_posix() not in (UP,MENU):os.link(f,dest)
        else:shutil.copyfile(f,dest)
    if ver=='3.4.4':
        with zipfile.ZipFile(release/'approved'/'Motiquies-3.4.4-CurseForge.zip') as z:
            for n in z.namelist():
                assert n.startswith('overrides/') and (work/n[10:]).resolve().is_relative_to(work)
                write(work,n[10:],z.read(n))
        write(work,'.motiquies-update/current',ver+'\n')
    if modern:shutil.copyfile(release/P(UP).name,work/UP)
    return work
def compare(root,v):
    for line in (feeds/f'Motiquies-{v}-update.txt').read_text('utf8').splitlines()[2:]:
        row=line.split('\t')
        if len(row)==7:assert digest(root/row[0])==row[2],(row[0],v)
    for path,data in private.items():assert (root/path).read_bytes()==data,path
def finalcheck(root):
    actual={p.relative_to(root).as_posix():digest(p) for p in (root/'mods').glob('*.jar')}
    baseline=json.loads((out/'final.json').read_bytes())
    diff={n for n,v in baseline.items() if actual.get(n)!=v}
    assert diff=={UP},diff
    assert actual[UP]==digest(dist/P(UP).name)
    extras=set(actual)-set(baseline)
    assert len(extras)==2 and 'mods/'+doll in extras and any('/DnDesires' in p for p in extras),extras
    print('verified',len(actual),'jars: release, new bootstrap, 2 official external downloads',flush=True)
def stage(root,which,mode='ok',platform='direct'):
    cp= [root/(UP if which=='boot' else MENU),out/'qa.jar']
    name='org.motiquies.'+('update.BootTest' if which=='boot' else 'menus.MenuTest')
    extra=[] if which=='boot' else [out/(which+'.tsv'),'end' if which==FINAL else platform]
    result=run([java,'-Dfile.encoding=UTF-8','-Duser.language=en','-Dstdout.encoding=UTF-8','-Dstderr.encoding=UTF-8','-cp',os.pathsep.join(map(str,cp)),name,root,feeds,mode,*extra],wd=root)
    with (root/'qa.txt').open('a',encoding='utf8') as fp:
        fp.write(f'{which} / {mode} / {platform}\n'+result+'\n')
    return result
def case(label,ver='3.4.3',platform='direct',mode='ok',modern=False):
    r=fresh(label,ver,modern)
    print('begin',r.name,flush=True)
    try:
        print(stage(r,'boot',mode if mode=='live' else 'ok')[-160:],flush=True)
        assert read(r,'pending')==BRIDGE, read(r,'failure.txt')
        compare(r,ver)
        result=stage(r,BRIDGE,mode,platform)
        print(result[-255:],flush=True)
        assert 'core=true' in result and 'READY' in result
        assert read(r,'healthy')==BRIDGE and read(r,'pending')==BRIDGE
        if platform=='windows':
            limit=time.monotonic()+25
            while digest(r/UP)!=digest(dist/P(UP).name) and time.monotonic()<limit:time.sleep(.12)
        assert digest(r/UP)==digest(dist/P(UP).name),read(r,'failure.txt')
        assert digest(r/'.motiquies-update'/('updater-before-'+(BASE_UPDATER if modern else legacy)+'.jar.bak'))==(BASE_UPDATER if modern else legacy)
        result=stage(r,'boot','nonet')
        assert read(r,'current')==BRIDGE and read(r,'pending')==FINAL, result[-700:]
        assert 'received 0' in result and 'using signed prefetch index' in result
        compare(r,BRIDGE)
        assert 'core=true' in stage(r,FINAL)
        assert read(r,'healthy')==FINAL
        stage(r,'boot','nonet')
        assert read(r,'current')==FINAL and read(r,'pending')==None and read(r,'hold')==None
        assert read(r,'failure.txt')==None
        finalcheck(r)
        print('success',label,flush=True)
    except Exception:
        if (r/'qa.txt').exists():print((r/'qa.txt').read_text(encoding='utf8')[-900:])
        raise
if __name__=='__main__':
    for cmd in sys.argv[1:]:
        if cmd=='setup':setup()
        elif cmd=='basic':case(cmd)
        elif cmd=='windows':case(cmd,platform='windows',mode='slow')
        elif cmd=='retry':case(cmd,'3.4.4','direct','retry')
        elif cmd=='mirror':case(cmd,'3.4.4','windows','mirror',True)
        elif cmd=='live':case(cmd,'3.4.3','windows','live')
        else:raise ValueError(cmd)
