"""Offline MIT build. Python >=3.11, Git, JDK 21, pinned upstream checkout, SDK and Jade JARs; no end-user instance writes."""
import argparse,hashlib,io,json,os,re,subprocess,sys,tempfile,tomllib,zipfile
from pathlib import Path
r=Path(__file__).resolve().parent
commit='7733c0b738d77d21bb3850244e6ebed3730ae276'
project='https://github.com/Motiquies/Jade-Liquid'
patch_sha='1ba9ea34064afd57563350bfe3c394cb9727d21984f4eda958a4431add36ad6a'
def require(check,msg):
    if not check:raise ValueError(msg)
def sha(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def args():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path)
    p.add_argument('--patched',action='store_true',help='Verify the exact local diff against the pinned Motiquies patch before compiling.')
    p.add_argument('--sdk',type=Path,required=True)
    p.add_argument('--sdk-lock',type=Path,required=True)
    p.add_argument('--mods',type=Path,required=True)
    p.add_argument('--out',type=Path)
    return p.parse_args()
def build(a):
    version='0.1.0-mqs352' if a.patched else '0.1.0'
    filename=f'jadeliquid-{version}.jar'
    a.source=a.source or r/('patched' if a.patched else 'Jade-Liquid')
    a.out=a.out or r/('dist-mqs352' if a.patched else 'dist')
    def git(*params):return subprocess.check_output(['git','-C',str(a.source),*params]).decode().strip()
    require(git('rev-parse','HEAD')==commit,'Unexpected upstream commit')
    edits={}
    if a.patched:
        diff=subprocess.check_output(['git','-C',str(a.source),'diff','--binary','--full-index','HEAD'])
        require(hashlib.sha256(diff).hexdigest()==patch_sha,'Unpinned patch')
        for h,f in re.findall(r'(?m)^index [a-f0-9]+\.\.([a-f0-9]+)(?: 100644)?\n--- [^\n]+\n\+\+\+ b/([^\n]+)',diff.decode('utf8')):
            edits[f]=h
        require(len(edits)==15 and not git('ls-files','--others','--exclude-standard'),'Unexpected patched files')
    else:
        require(not git('status','--porcelain','--untracked-files=all'),'Dirty upstream source')
    sdk=json.loads(a.sdk_lock.read_bytes())['sdk']
    pins={'Jade-1.21.1-NeoForge-15.10.6.jar':'276f1f65a20d04f536989c4f311949d770b52c440c23c2b904a08860f3c93810','JadeAddons-1.21.1-NeoForge-6.1.0.jar':'5f242668ad710092964d4d9afda8a94fa2401665ea13eea67d55d07e4dff8a64'}
    for folder,spec in [(a.sdk,sdk),(a.mods,pins)]:
        for name,value in spec.items():
            require(Path(name).name==name and sha(folder/name)==value,'Hash mismatch for '+name)
    compiler=Path(os.environ['JAVA_HOME'])/'bin'/('javac.exe' if os.name=='nt' else 'javac')
    compiler_version=subprocess.check_output([compiler,'-version'],encoding='utf8').strip()
    require(compiler_version.startswith('javac 21.'),compiler_version)
    top=['neoforge-21.1.248-universal.jar','neoforge-21.1.248-client.jar','client-1.21.1-20240808.144430-srg.jar']
    require(set(top)<=sdk.keys(),'Pinned Minecraft + NeoForge compile inputs missing')
    # Exact classpath precedence from upstream build.ps1. Jade Addons is a compatibility peer, not a compile dependency.
    cp=[a.sdk/f for f in top]+[a.mods/next(iter(pins))]+[a.sdk/f for f in sdk if f not in top]
    files=git('ls-files','--','src/main/').splitlines()
    for f in [*files,'LICENSE']:
        require(git('hash-object','--no-filters',f)==(edits.get(f) or git('rev-parse',commit+':'+f)),'Use git -c core.autocrlf=false checkout for byte-identical sources: '+f)
    src=sorted((a.source/f).resolve() for f in files if f.endswith('.java'))
    resources={f[len('src/main/resources/'):]: (a.source/f).read_bytes() for f in files if f.startswith('src/main/resources/')}
    resources['LICENSE']=(a.source/'LICENSE').read_bytes()
    meta=tomllib.loads(resources['META-INF/neoforge.mods.toml'].decode())
    require(meta['license']=='MIT' and b'Copyright (c) 2027 zfwear' in resources['LICENSE'],'License mismatch')
    require(meta['mods'][0]['version']==version and meta['mods'][0]['modId']=='jadeliquid','Unexpected identity')
    for f,data in resources.items():
        if f.endswith('.json'):json.loads(data)
    with tempfile.TemporaryDirectory(prefix='jadeliquid-') as tmp:
        work=Path(tmp)
        classes=work/'classes';classes.mkdir()
        lines=['-encoding','UTF-8','-proc:none','-nowarn','-d','"'+classes.as_posix()+'"','-cp','"'+os.pathsep.join(f.resolve().as_posix() for f in cp)+'"']
        lines+=['"'+f.as_posix()+'"' for f in src]
        argfile=work/'compile.args';argfile.write_text('\n'.join(lines)+'\n',encoding='utf8')
        subprocess.run([compiler,'@'+str(argfile)],cwd=work,check=True)
        compiled={f.relative_to(classes).as_posix():f.read_bytes() for f in classes.rglob('*.class')}
        require(compiled and all(f.startswith('com/zfwear/jadeliquid/') and d[:4]==b'\xca\xfe\xba\xbe' and int.from_bytes(d[6:8],'big')==65 for f,d in compiled.items()),'Unexpected compiler output')
        files_out={**resources,**compiled}
        data=io.BytesIO()
        with zipfile.ZipFile(data,'w') as z:
            manifest=f'Manifest-Version: 1.0\r\nImplementation-Version: {version}\r\n\r\n'.encode('ascii')
            for name,value in [('META-INF/MANIFEST.MF',manifest),*sorted(files_out.items())]:
                info=zipfile.ZipInfo(name,(2027,1,1,0,0,0))
                info.create_system=3;info.external_attr=0o100644<<16
                z.writestr(info,value,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(data) as z:
        require(z.testzip() is None and z.read('LICENSE')==resources['LICENSE'],'Jar verification failed')
    blob=data.getvalue()
    a.out.mkdir(parents=True,exist_ok=True)
    for fn,b in [(filename,blob),('LICENSE',resources['LICENSE'])]:
        target=a.out/fn
        if target.exists(): require(target.read_bytes()==b,'Refusing to replace '+str(target))
        else:target.write_bytes(b)
    build={'id':'jadeliquid','name':'Jade Liquid','version':version,'file':filename,'sha256':sha(a.out/filename),'bytes':len(blob),
           'upstream':project,'commit':commit,'license':'MIT','notice':'Copyright (c) 2027 zfwear','side':'client',
           'dependencies':meta['dependencies']['jadeliquid'],'compile':compiler_version,'javaSources':len(src),'classes':len(compiled),'sdkFiles':len(sdk),'sdkLockSha256':sha(a.sdk_lock),'runtimePeers':pins}
    if a.patched:build['patchSha256']=patch_sha
    (a.out/'build.json').write_bytes((json.dumps(build,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
    print(compiler_version,len(src),'sources',len(compiled),'classes',filename,len(blob),build['sha256'])
if __name__=='__main__':build(args())
