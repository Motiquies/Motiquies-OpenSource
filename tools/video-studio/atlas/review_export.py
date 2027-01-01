"""Render an episode. Reuse the reviewed music only when duration and chapters can match."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,sys,subprocess,os,json,shutil
import quiet,trail_story as story,trail_credits as credits
from trail_plan import FILMS
from fractions import Fraction

def finish(key,original,delivery,sheet,render=False):
    f=FILMS[key]
    maybe=original/'分集'/f.file.name
    before=credits.describe(maybe)[0]
    media=f.file.with_name(f.file.stem+'.silent.mp4')
    final=delivery/'分集'/f.file.name
    sub=delivery/'分集字幕'/f.sub.name
    if final.exists() or sub.exists():
        raise FileExistsError(final)
    if not media.exists():
        if not render:raise FileNotFoundError(media)
        chunk=Path("parts/series")/("S"+key+".mp4")
        if chunk.exists():
            story.activate(key)
            story.silent.pack(key)
        else:
            story.run(key)
    video,chapters,unused=credits.describe(media)
    if unused:raise ValueError('Not a silent render')
    if not f.sub.is_file():raise ValueError('Missing subtitles')
    for p in [final.parent,sub.parent]:p.mkdir(exist_ok=True,parents=True)
    oldn=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',maybe],text=True).strip().split(',')[0])
    score=maybe
    if f.length!=oldn:
        from review_sound import stage
        score,sheet=stage(key,oldn,Path(os.environ['MAP']))
    with TemporaryDirectory(dir=delivery,prefix='work-') as temp:
        temp=Path(temp)
        target=temp/'scored.mp4'
        subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-i',media,'-i',score,
                        '-map','0:v:0','-map','1:a:0','-map_chapters','0','-map_metadata','0',
                        '-c','copy','-movflags','+faststart',target],check=True)
        if credits.audio_hash(target)!=credits.audio_hash(score):
            raise ValueError('audio')
        check=temp/'checked.mp4'
        doc=credits.credit(target,check,sheet,key)
        v,newc,sound=credits.describe(check)
        assert doc['frames']==f.length
        if newc!=chapters:raise ValueError('chapter mismatch')
        subprocess.run(['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-threads','3','-i',check,
                        '-map','0:v','-map','0:a','-f','null','-'],check=True)
        assert not final.exists() and not sub.exists()
        check.rename(final)
        shutil.copyfile(f.sub,sub)
        (Path("proof")/(key+"-finished.json")).write_text(json.dumps(doc,indent=2),encoding="utf8")
        print('verified',key,f.length,final.stat().st_size,flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument("previous",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("credits",type=Path)
    cli.add_argument("keys",nargs='+',choices=list(FILMS))
    cli.add_argument('--render',action='store_true')
    a=cli.parse_args()
    for k in a.keys: finish(k,a.previous.resolve(),a.output.resolve(),credits.read_sheet(a.credits),a.render)
