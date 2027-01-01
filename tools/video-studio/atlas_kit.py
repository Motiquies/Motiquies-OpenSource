"""Prepare and check the 27-episode route-card edit in an isolated directory."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
import videokit as vk
HERE=Path(__file__).resolve().parent

def assets(base,mapping=None):
    """Validate the whole visual pack before copying any file. No online fallback."""
    files=[]
    rows=vk.read('atlas-inputs.json')['files']
    if not rows: raise ValueError("Empty input list")
    aliases=set()
    for row in rows:
        key=row['path']
        if key.casefold() in aliases:raise ValueError('Ambiguous media key '+key)
        aliases.add(key.casefold())
        path=vk.child(base,key) if not mapping else vk.mapped(base,mapping[key])
        if path.suffix.lower()!=Path(key).suffix.lower():
            raise ValueError('Unexpected alias extension '+key)
        if row['kind']=='retouch-cache':
            if not key.startswith('pointers/') or path.suffix!='.sqlite':
                raise ValueError('Unexpected repair cache '+key)
        elif row['kind'] not in {'visual','previous-export'} or path.suffix.lower() not in {'.png','.jpg','.jpeg','.mp4','.webp','.mov'}:
            raise ValueError('Unexpected visual '+key)
        if not path.is_file() or path.stat().st_size!=row['bytes']:
            raise ValueError('Missing or wrong input size '+key)
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=row['sha256']:
                raise ValueError('Input checksum changed '+key)
        files.append((key,path,row['sha256']))
    return files


def prepare(dest,media=None,aliases=None):
    root=vk.outside(dest)
    if media and aliases:raise ValueError('Choose one input method')
    if aliases:
        pending=assets(aliases.resolve(strict=True).parent,vk.read_map(aliases,'atlas'))
    elif media:
        pending=assets(media.resolve(strict=True))
    else:pending=[]
    focus=vk.prepare(root)
    for file in sorted((HERE/'atlas').iterdir()):
        if not file.is_file() or file.suffix not in vk.TEXT:
            raise ValueError("Unexpected replacement "+file.name)
        path=vk.child(HERE/'atlas',file.name)
        target=vk.child(focus,file.name)
        target.write_bytes(path.read_bytes())
    for file in (HERE/'atlas-timing').rglob('*.json'):
        rel=file.relative_to(HERE/'atlas-timing').as_posix()
        path=vk.child(HERE/'atlas-timing',rel)
        target=vk.child(root,rel)
        target.parent.mkdir(exist_ok=True,parents=True)
        with target.open('xb') as stream:
            stream.write(path.read_bytes())
    with (focus/'atlas_plan.py').open('xb') as stream:
        stream.write((HERE/'atlas_plan.py').read_bytes())
    for key,source,expected in pending:
        dst=vk.child(root,key)
        dst.parent.mkdir(exist_ok=True,parents=True)
        with source.open('rb') as reader, dst.open('xb') as dst_stream:
            shutil.copyfileobj(reader,dst_stream)
        with dst.open('rb') as copied:
            if hashlib.file_digest(copied,'sha256').hexdigest()!=expected:
                raise ValueError('Source changed during preparation '+key)
    for name in ('parts/series','deliver/分集','deliver/分集字幕'):
        (focus/name).mkdir(exist_ok=True,parents=True)
    return focus

def environment(focus,plan=True):
    work=focus.parents[1]
    env=os.environ.copy()
    for key in list(env):
        if key.startswith(('MQ_', 'GUIDE_', 'PYTHONOPTIMIZE')):env.pop(key)
    env.update(RET=str(work),TAKES=str(work/'takes'),GUI=str(work/'gui'),WEB=str(work/'web'),
               ROUTE=str(work/'delivery'),DEL=str(work/'delivery'),PREV=str(work/'previous'),
               MAP=str(work/'audio'),REVIEW_ICONS=str(focus/'tool-icons'),
               MQ_GUIDE_RUSHES=str(work/'gallery'),PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    if plan:env['MQ_PLAN_ONLY']='1'
    return env

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('plan','check','prepare'))
    parser.add_argument('--out',type=Path,required=True)
    source=parser.add_mutually_exclusive_group()
    source.add_argument('--map',type=Path)
    source.add_argument('--media',type=Path)
    args=parser.parse_args()
    if args.command!='prepare' and (args.map or args.media):
        parser.error("Text checks do not use media. Prepare assets in another workspace.")
    if not __debug__:raise ValueError("Run without -O")
    focus=prepare(args.out,args.media,args.map)
    if args.command=='prepare':
        print(focus)
        return
    subprocess.run([sys.executable,'-B','-X','utf8','atlas_plan.py'],cwd=focus,
        env=environment(focus),check=True)
    if args.command=='check':
        if vk.read('atlas-checks.json')!=json.loads((focus/'atlas-checks.json').read_bytes()):
            raise ValueError("The episode plan changed. Check the chapter and subtitle differences.")
        if vk.read('voice-352-checks.json')!=json.loads((focus/'voice-352-checks.json').read_bytes()):
            raise ValueError("The optional 08 voice timeline changed. Verify the sources and captions.")
        print('Atlas checks match')
if __name__=='__main__':main()
