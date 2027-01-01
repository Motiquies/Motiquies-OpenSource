"""Audit the published review folder. No media changes and no private paths in deliverables."""
import argparse,csv,hashlib,json,re,subprocess as sp
from pathlib import Path as P
from collections import Counter
from pulse_qc import audit

def read(p):
    return json.loads(p.read_text('utf-8-sig'))

def norm(s):
    return re.sub(r'[^\w]', '',s.casefold())

def stamp(x):
    h,t=divmod(round(x),3600);m,s=divmod(t,60)
    return f'{h:02d}:{m:02d}:{s:02d}'

def inspect(v):
    cmd=['ffprobe','-loglevel','error','-print_format','json','-show_entries',
         'stream=codec_name,codec_type,sample_rate,width,height,nb_frames,duration,r_frame_rate:chapter=start_time,end_time',str(v)]
    return json.loads(sp.check_output(cmd))

def srt(s,duree):
    cues=re.findall(r'(?m)^(\d+)\n(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)',s)
    last=0
    for idx,c in enumerate(cues,1):
        i,a,b,c,d,e,f,g,h=map(int,c)
        start=a*3600+b*60+c+d/1000;end=e*3600+f*60+g+h/1000
        assert start>=last-.02 and end>start and end<=duree+.02 and idx==i,(i,start,end,duree,last)
        last=end
    return len(cues)

def run(root,rs):
    base=root/'审片对照'
    films=[(p,False) for p in sorted((rs/'card-film').glob('*/assembly/verified.json'))]
    films.extend((p,True) for p in sorted(rs.glob('standalone-*/assembly/verified.json')))
    assert len(films)==30
    names=set()
    tracklist=[];rows=[];spec=[];ledger={};nudges=[]
    for p,extra in films:
        tr=read(p)
        video=root/('分镜样片' if extra else '分集')/tr['filename']
        assert video.exists()
        subs=(root/('分镜样片' if extra else '分集字幕'))
        [sub]=[q for q in (subs/(video.stem+'.srt'),subs/(video.stem+'.zh-CN.srt')) if q.is_file()]
        assert video.name not in names;names.add(video.name)
        with video.open('rb') as data: digest=hashlib.file_digest(data,'sha256').hexdigest()
        assert digest==tr['sha256'],video.name
        probe=inspect(video)
        [v]=[s for s in probe['streams'] if s['codec_type']=='video']
        [a]=[s for s in probe['streams'] if s['codec_type']=='audio']
        assert v['width']==1920 and v['height']==1080 and v['r_frame_rate']=='60/1' and v['codec_name']=='h264'
        assert a['codec_name']=='aac' and int(a['sample_rate'])==48000
        assert abs(float(v['duration'])-float(a['duration']))<.05
        assert int(v['nb_frames'])==tr['frames'] and abs(tr['length']-float(v['duration']))<1/60
        assert len(probe['chapters'])==tr['chapters']
        text=sub.read_text('utf-8-sig')
        assert srt(text,tr['length'])==tr['subtitles'],video.name
        for term in ('教学机','虚拟机','测试环境','这次测试','实测环境','光盘','光驱','测试机','调试用','复拍','试验机','这次实拍','拍摄过程'):
            if term in text:nudges.append((video.name,term))
        for credit in tr['credit']:
            title=credit['title']
            name=norm(title)
            assert name and name not in ledger,(title,video.name)
            assert not any(x in name for x in ['unpianosurlamer','钢琴的天空'])
            ledger[name]=video.name
            tracklist.append([video.stem,stamp(credit['start']),title,credit['artist']])
        assert tr['credit']
        qa_key=(tr['episode'] if not extra else ('sample' if video.name.startswith('01D-') else None))
        pa,pb='',''
        if qa_key:
            after=rs/'pulse-check/after'/(qa_key+'.json')
            if not after.is_file() or read(after)['stamp']!=video.stat().st_mtime_ns:
                audit(qa_key,'after',True)
            assert read(after)['stamp']==video.stat().st_mtime_ns
            pa=read(after)['metrics']['hits']
            before=rs/'pulse-check/before'/(qa_key+'.json')
            pb=read(before)['metrics']['hits'] if before.exists() else ''
            if pa:nudges.append((video.name,'background '+str(pa)))
        spec.append(dict(name=video.name,sha256=digest,chapters=tr['chapters'],seconds=tr['length'],sub=tr['subtitles'],extra=extra,pulseBefore=pb,pulseAfter=pa))
        rows.append([video.stem,stamp(tr['length']),tr['chapters'],tr['subtitles'],len(tr['credit']),pb,pa,digest])
        print(video.name,'OK',flush=True)
    assert names=={v.name for leaf in ('分集','分镜样片') for v in (root/leaf).glob('*.mp4')}
    assert not nudges,nudges
    for nm,headers,items in [('逐集检查',['片名','时长','章节','字幕条数','曲数','旧路线图亮度突变次数','新版路线图亮度突变次数','成片 SHA-256'],rows),
                             ('配乐索引',['片名','开始时间','曲名','音乐人'],tracklist)]:
        with (base/(nm+'.csv')).open('w',newline='',encoding='utf-8-sig') as output:
            w=csv.writer(output);w.writerow(headers)
            w.writerows([['\''+x if isinstance(x,str) and x.startswith(('=', '+','-','@')) else x for x in row] for row in items])
    summary={}
    for key,flag in [('lessons',False),('samples',True)]:
        items=[q for q in spec if q['extra']==flag]
        summary[key]=dict(count=len(items),runtime=stamp(sum(q['seconds'] for q in items)),chapters=sum(q['chapters'] for q in items),
                          subtitles=sum(q['sub'] for q in items),pulseSampled=sum(q['pulseAfter']!='' for q in items),pulseBefore=sum(q['pulseBefore'] or 0 for q in items),pulseAfter=sum(q['pulseAfter'] or 0 for q in items))
    summary['uniqueCredits']=len(ledger)
    (rs/'pulse-check/final-report.json').write_text(json.dumps(dict(summary=summary,films=spec),ensure_ascii=False,indent=2),'utf8')
    print(summary)

if __name__=='__main__':
    import os
    run(P(os.environ['DEL']).parent/'入门指南-路线卡片版',P(os.environ['RET']))
