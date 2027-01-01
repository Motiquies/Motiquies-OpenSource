"""Compile actual episode plans and UTF-8 subtitles. Does not render or open media."""
from pathlib import Path
import hashlib, importlib, json, os, sys
if __name__=='__main__' and (not __debug__ or os.environ.get('MQ_PLAN_ONLY')!='1'):
    raise SystemExit('Use atlas_kit.py check from the studio directory.')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    def guard(event,args):
        if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.system'):
            raise RuntimeError('Network and subprocesses are disabled during planning')
        if event=='open' and isinstance(args[0],(str,bytes)):
            path=Path(os.fsdecode(args[0]))
            if path.suffix.lower() in {'.png','.jpg','.jpeg','.webp','.mp4','.mov','.webm','.flac','.mp3','.aac','.wav','.woff','.ttf','.sqlite'}:
                raise RuntimeError('Unexpected media read during planning '+path.name)
    sys.addaudithook(guard)
    import atlas_viewer as viewer
    import atlas_zero as zero
    import re
    import atlas_edit as edit
    from log_walk import Walk, dump, meta
    from trail_plan import FILMS
    work=Path(os.environ['RET'])/'plans'
    work.mkdir()
    report={}
    custom={'01B':'field_protection','01C':'field_tools','01D':'field_scan','sample':'finder_take'}
    main=sorted(viewer.EXPECTED)
    assert len(main)==27 and set(main)==set(FILMS)|{'01B','01C','01D'}, (main,sorted(FILMS))
    assert not any('07' in row[3].split() for row in viewer.ROUTES if row[0]=='return')
    for name in main+['sample','uninstall','logclip']:
        folder=work/name
        folder.mkdir()
        exact=None
        if name=='00':
            zero.prep()
            labels,subs,_=zero.o.listing()
            length=zero.SECS[-1]
        elif name in custom:
            p=importlib.import_module(custom[name]).build()
            labels,length=p.labels,p.total
            p.folder=folder
            p.notes()
            exact=folder/'text.srt'
        elif name=='logclip':
            p=Walk()
            labels,subs,length=p.chapters,p.subs,p.frames
        elif name=='uninstall':
            from example_reel import Uninstall
            p=Uninstall()
            labels,subs,length=p.labels,p.subs,p.total
        else:
            p=edit.Plan(edit.start(name))
            for n in range(len(p.f.path)):
                take=getattr(edit.shot(p.f,n),'retake','')
                if take and take not in ('repair-01-first','repair-02-apps'):
                    raise ValueError('Unknown classroom take in '+name)
            p.notes(folder)
            labels,subs,length=p.labels,p.subs,p.total
            exact=folder/'text.srt'
        if not exact:
            exact=folder/'text.srt'
            dump(exact,subs)
            meta(folder/'chapters.txt',labels,length)
        assert labels[0][0]==0 and all(b[0]>a[0] for a,b in zip(labels,labels[1:]))
        assert length>labels[-1][0] and all(text.strip() for _,text in labels)
        cues=exact.read_text('utf-8-sig').count(' --> ')
        clock=re.compile(r'(?m)^([0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3}) --> ([0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3})$')
        times=clock.findall(exact.read_text('utf-8-sig'))
        def ticks(t):
            h,m,s,ms=map(int,re.split('[:,]',t))
            assert m<60 and s<60
            return 3600000*h+60000*m+1000*s+ms
        last=0
        for a,b in times:
            assert last<=ticks(a)<ticks(b)<=round(length*1000/60)+1, (name,a,b,last)
            last=ticks(b)
        assert cues>1 and length>0 and len(times)==cues
        report[name]=dict(frames=length,chapters=len(labels),subtitles=cues,
             srt=sha(exact.read_bytes().replace(b'\r\n',b'\n')),
             chapter_sha256=sha((folder/'chapters.txt').read_bytes().replace(b'\r\n',b'\n')))
        print(name,length,len(labels),cues,flush=True)
    totals={k:sum(report[n][k] for n in main) for k in ('frames','chapters','subtitles')}
    all_data=dict(frame_rate=60,episodes={k:report[k] for k in main},
                  examples={k:report[k] for k in report if k not in main},**totals)
    Path('atlas-checks.json').write_text(json.dumps(all_data,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('27 lessons and 3 samples', totals)
    # Keep the alternate guide out of the 27-episode totals.
    import voice352
    overlay=voice352.stageplan()
    dst=work/'voice-352'
    dst.mkdir()
    meta(dst/'chapters.txt',overlay.labels,overlay.total)
    dump(dst/'text.srt',overlay.subs)
    assert len(list(voice352.markers()))==23
    assert all(len(words)*60/(b-a)<6.6 for a,b,words in voice352.transcript())
    alt=dict(frames=overlay.total,chapters=len(overlay.labels),subtitles=len(overlay.subs),
             srt=sha((dst/'text.srt').read_bytes().replace(b'\r\n',b'\n')),
             chapter_sha256=sha((dst/'chapters.txt').read_bytes().replace(b'\r\n',b'\n')),
             start=voice352.START,excerpt=voice352.END,
             shot_lengths=voice352.FCOUNT,shot_starts=voice352.OFF)
    Path('voice-352-checks.json').write_text(json.dumps(alt,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Optional voice edit',alt['frames'],alt['excerpt'],flush=True)

if __name__=='__main__':main()
