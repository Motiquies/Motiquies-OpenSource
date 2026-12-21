"""Build only the historical archive with local dependencies and operator-supplied settings."""
import argparse,hashlib,io,json,os,re,subprocess,tempfile,zipfile
from pathlib import Path

def digest(data):
    """Return the lowercase SHA-256 hex digest of bytes."""
    return hashlib.sha256(data).hexdigest()

def main():
    """Compile one historical component and rebuild its byte-exact archive from the lock."""
    cli=argparse.ArgumentParser()
    cli.add_argument('component',choices=('moon','pattern'))
    cli.add_argument('javac',type=Path)
    cli.add_argument('sdk',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    src=Path(__file__).resolve().parent/args.component
    lock=json.loads((src/'lock.json').read_bytes())
    pinned=lock['inputs']
    deps=[]
    # Verify each pinned SDK jar name and digest before handing it to javac.
    for k,value in pinned.items():
        f=args.sdk/k
        if f.name!=k or digest(f.read_bytes())!=value:raise ValueError('SDK mismatch: '+k)
        deps.append(str(f.resolve()))
    # Output must stay outside the historical module directory.
    if args.output.resolve().is_relative_to(src.parent):raise ValueError('Use a separate output directory')
    args.output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output)as tmp:
        stage=Path(tmp)
        inputs=[]
        for f in sorted(src.glob('*.java')):
            data=f.read_bytes()
            if args.component=='moon':
                # Substitute the operator-supplied legacy host into the staged source copy only.
                host=os.environ.get('MOTIQUIES_LEGACY_TRANSFER_HOST','')
                if not re.fullmatch(r'[a-zA-Z0-9.-]{1,253}',host):
                    raise ValueError('Missing operator-supplied legacy host')
                data=data.replace(b'__OPERATOR_HOST__',host.encode('ascii'))
            dest=stage/f.name
            dest.write_bytes(data)
            inputs.append(dest)
        subprocess.run([args.javac,'--release','21','-encoding','UTF-8','-proc:none','-cp',os.pathsep.join(deps),'-d',stage,*inputs],check=True)
        buffer=io.BytesIO()
        with zipfile.ZipFile(buffer,'w')as archive:
            for item in lock['entries']:
                name=item['name']
                if name.endswith('.class'):
                    data=(stage/name).read_bytes()
                else:
                    # Resources are stored with LF then re-encoded to the locked line ending.
                    data=(src/Path(name).name).read_bytes().replace(b'\r\n',b'\n')
                    if item['crlf']:data=data.replace(b'\n',b'\r\n')
                if digest(data)!=item['sha256']:raise ValueError('Entry mismatch: '+name)
                # Reproduce the historical ZIP metadata exactly.
                entry=zipfile.ZipInfo(name,tuple(item['stamp']))
                entry.create_system=0
                entry.external_attr=2176188416
                archive.writestr(entry,data,compress_type=zipfile.ZIP_DEFLATED)
        payload=buffer.getvalue()
        if digest(payload)!=lock['sha256']:raise ValueError('Historical archive differs')
        # Exclusive create refuses to overwrite an existing artifact.
        with (args.output/lock['artifact']).open('xb')as stream:stream.write(payload)
        print(args.component,digest(payload))
if __name__=='__main__':main()
