"""Build the 3.4.5 bridge and unsigned MQ1 plans. No credentials or network access."""
from __future__ import annotations
from pathlib import Path
import hashlib, io, json, os, struct, subprocess, sys, tempfile, zipfile

HERE = Path(__file__).resolve().parent
MENU = 'mods/motiquies-menus-0.2.11.jar'
UP = 'mods/motiquies-updater.jar'
CONFIG = 'kubejs/config/client.json'
BRIDGE, FINAL = '3.4.5', '3.5.0'
ENGINE = 'f13281c5853b42a5c8666f879b18672959384051d6ce1e813704629c5350b6e8'
INPUTS = {
    'Motiquies-3.4.3-update.txt': '96bfc0021881997ae1cd81cf9ae95ed8b2bcd33eca49594ac5b0599007cbc28f',
    'Motiquies-3.4.4-update.txt': '7fd87323dd4899298a83067b0913088a2114488cb52fff0e86c5d6bf0fafab35',
    'Motiquies-3.4.4-CurseForge.zip': 'a997c0dccc7af960cb62123d71606641904c331424758ced6ddf59c8c7744e60',
    'Motiquies-3.5.0-CurseForge.zip': 'ce7554c5318737c1d83a47856774ba7bcd6be1b8ab7faceff77a3ac2fd63e9ec',
    f'Motiquies-engine-{ENGINE}.bin': ENGINE,
}
LEGACY_MENU = 'dd8fbdbb9923fe0d55a8c480efa43dbfa228266b51cb8c0908829da197ab109b'
BASE_UPDATER = 'e48016f630ebc3e08cc2cd722c80832970963bc2eb565a2b2c20d1e0db8c60e4'
BASE_MENU = 'ce83b1e4087a4a18cc6706debde3edcfcc89776c211d297c0904fbb548e8e0b0'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def jar(files):
    out = io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        for name, data in files.items():
            z.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    return out.getvalue()

def unzip(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        check(len(z.namelist()) == len(set(z.namelist())), "duplicate entries")
        return {name:z.read(name) for name in z.namelist()}

def compile_java(opts, temp, package, extra, replace):
    src, dest = temp/package, temp/(package+'-classes')
    src.mkdir()
    dest.mkdir()
    sources=sorted((HERE/package).glob('*.java'))
    if package=='updater':
        shared=HERE.parents[2]/'modules/rc3/updater/src/org/motiquies'
        sources.extend([shared/'update/Early.java',shared/'transaction/Engine.java'])
    for file in sources:
        text = file.read_text(encoding='utf8')
        for old, new in replace.items():
            text = text.replace(old,new)
        (src/file.name).write_text(text,encoding='utf8',newline='\n')
    cp = os.pathsep.join(str(x) for x in extra + opts['cp'])
    tool = Path(opts['jdk'])/('javac.exe' if os.name=='nt' else 'javac')
    args = ['--release','21','-encoding','UTF-8','-proc:none','-classpath',cp,'-d',str(dest)]
    args.extend(str(p) for p in sorted(src.glob('*.java')))
    argfile = temp/(package+'.args')
    argfile.write_text('\n'.join('"'+v.replace('\\','/')+'"' for v in args),encoding='utf8')
    subprocess.run([tool,'@'+str(argfile)],check=True)
    return {p.relative_to(dest).as_posix():p.read_bytes() for p in sorted(dest.rglob('*.class'))}

def payloads(opts, temp, base_menu, updater, menu_hash=BASE_MENU):
    check(sha(updater)==BASE_UPDATER and sha(base_menu)==menu_hash,'unexpected release inputs')
    old = unzip(updater)
    bytecode=compile_java(opts,temp,'updater',[],{})
    check(all(n in bytecode for n in old if n.endswith('.class')), 'Incomplete updater sources')
    old.update(bytecode)
    old['META-INF/MANIFEST.MF'] = old['META-INF/MANIFEST.MF'].replace(b'Implementation-Version: 1.0.0',b'Implementation-Version: 1.1.0')
    patched = jar(old)
    check(len(patched)<=262144,'bootstrap size')
    menu = temp/'release-menu.jar'
    menu.write_bytes(base_menu)
    overlay = compile_java(opts,temp,'menus',[menu],{'@UPDATER_SHA256@':sha(patched)})
    worker = 'org/motiquies/menus/UpdaterBootstrapMigration.class'
    core = 'motiquies-bootstrap/updater.jar'
    overlay[core] = patched
    overlay['motiquies-bootstrap/worker.jar'] = jar({worker:overlay[worker],core:patched})
    before = unzip(base_menu)
    before.update(overlay)
    return patched, jar(before)

def bounds(blob):
    result = {}
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for i in z.infolist():
            check(i.filename.startswith('overrides/') and i.compress_type==8, 'bad delta')
            size1,size2 = struct.unpack_from('<HH',blob,i.header_offset+26)
            result[i.filename[10:]] = [sha(z.read(i)),str(i.header_offset+30+size1+size2),
                                        str(i.compress_size),str(i.file_size),str(len(blob))]
    return result

LOCK=json.loads((HERE/'inputs.lock.json').read_bytes())

def outside(path):
    # A checkout must stay source-only, including during test runs.
    p=Path(path).resolve()
    check(not p.is_relative_to(HERE.parents[2]),'Output inside the checkout')
    return p

def verify_inputs(opts):
    opts=dict(opts)
    if "sdk" in opts:
        opts["cp"]=[str(Path(opts["sdk"])/k) for k in LOCK["sdk"]]
    check([Path(f).name for f in opts["cp"]]==list(LOCK["sdk"]),'Wrong classpath order or names')
    for file in map(Path,opts["cp"]):
        check(sha(file.read_bytes())==LOCK["sdk"][file.name],str(file.name))
    tool = Path(opts['jdk'])/('javac.exe' if os.name=='nt' else 'javac')
    version=subprocess.check_output([tool,"-version"],text=True).strip()
    check(version=="javac "+LOCK["jdk"],"Compiler mismatch: "+version)
    return opts

def rebuild_player_files(opts, output):
    """Use just the two standard released client packages and SDK. No feed or network."""
    output=outside(output)
    check(not output.exists() or not any(output.iterdir()),'Use an empty external output directory')
    opts=verify_inputs(opts)
    for name in ('old','full'):
        with open(opts[name],'rb') as stream:
            check(hashlib.file_digest(stream,'sha256').hexdigest()==LOCK['tests'][name],name)
    with zipfile.ZipFile(opts['old']) as old,zipfile.ZipFile(opts['full']) as new:
        base=old.read('overrides/'+MENU)
        updater=new.read('overrides/'+UP)
        config=old.read('overrides/'+CONFIG).replace(b'Motiquies 3.4.3',b'Motiquies 3.4.5')
    with tempfile.TemporaryDirectory() as td:
        patched,menu=payloads(opts,Path(td),base,updater,LEGACY_MENU)
    delta=jar({'overrides/'+MENU:menu,'overrides/'+CONFIG:config})
    outputs={'Motiquies-'+BRIDGE+'-CurseForge.zip':delta, Path(UP).name:patched,Path(MENU).name:menu}
    result={k:sha(v)for k,v in outputs.items()}
    check(result=={k:v for k,v in LOCK["issued"].items() if not k.endswith('.unsigned')},'Player files differ')
    output.mkdir(parents=True,exist_ok=True)
    for name,data in outputs.items():
        (output/name).write_bytes(data)
    (output/'build.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result,indent=2))

def build(opts, output):
    output=outside(output)
    check(not output.exists() or not any(output.iterdir()),'Use an empty external output directory')
    opts=verify_inputs(opts)
    root = Path(opts['release'])
    folder = root/'approved'
    output.mkdir(parents=True,exist_ok=True)
    for n,h in INPUTS.items():
        check(sha((folder/n).read_bytes())==h,n)
    previous = unzip((folder/'Motiquies-3.4.4-CurseForge.zip').read_bytes())
    with tempfile.TemporaryDirectory() as td:
        patched, menu = payloads(opts,Path(td),previous['overrides/'+MENU], (root/Path(UP).name).read_bytes())
    config = previous['overrides/'+CONFIG].replace(b'Motiquies 3.4.4',b'Motiquies 3.4.5')
    check(json.loads(config)['window_title']=='Motiquies 3.4.5','title mismatch')
    blob = jar({'overrides/'+MENU:menu,'overrides/'+CONFIG:config})
    index = bounds(blob)
    zname = 'Motiquies-'+BRIDGE+'-CurseForge.zip'
    (output/zname).write_bytes(blob)
    (output/Path(UP).name).write_bytes(patched)
    (output/Path(MENU).name).write_bytes(menu)
    names = [zname, Path(UP).name, Path(MENU).name]
    for source, target in [('3.4.3',BRIDGE),('3.4.4',BRIDGE),(BRIDGE,FINAL)]:
        origin = '3.4.3' if source=='3.4.3' else '3.4.4'
        lines=(folder/('Motiquies-'+origin+'-update.txt')).read_text(encoding='utf8').splitlines()[2:]
        body=['\t'.join(['MQ1',source,target,'1.21.1/21.1.248','START','END',ENGINE])]
        changes = []
        for line in lines:
            row = line.split('\t')
            if row[0]=='base' and row[1]==MENU and source==BRIDGE:
                row[2] = sha(menu)
            elif row[0] not in ('base','id'):
                check(len(row)==7 and row[0]!=UP,'plan')
                path=row[0]
                if source==BRIDGE:
                    if path in index:row[1] = index[path][0]
                elif path in index:
                    if origin=='3.4.4':check(row[1]==sha(previous['overrides/'+path]),'preimage')
                    row[2:] = index[path]
                else:continue
                changes.append(path)
            body.append('\t'.join(row))
        check(len(changes)==(34 if source==BRIDGE else 2),'change count')
        names.append(source+'.unsigned')
        (output/names[-1]).write_bytes(('\n'.join(body)+'\n').encode('utf8'))
    report = {n:sha((output/n).read_bytes()) for n in names}
    (output/'build.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    check(report==LOCK['issued'],'Build differs from the reviewed preview. Do not distribute.')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operator',type=Path,help='External JSON with jdk, sdk, old and full paths')
    parser.add_argument('output',type=Path,help='Empty external directory')
    parser.add_argument('--plans',action='store_true',help='Require historical approved inputs, also rebuild unsigned plans')
    args=parser.parse_args()
    (build if args.plans else rebuild_player_files)(json.loads(args.operator.read_bytes()),args.output.resolve())
