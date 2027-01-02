"""Organise finished, unmodified files without publishing or copying them into the site."""
from pathlib import Path
import csv, hashlib, json, os, re, shutil, sys, subprocess
from urllib.parse import unquote
from decimal import Decimal
from settings import WORK
original=Path(os.environ['MQ_BASE_REVIEW']).resolve(strict=True)
review=WORK/'review'
dest=WORK/'delivery'
proof=WORK/'proof'
ex=r'(<script type="application/json" id="library">)(.+?)(</script>)'
def info():
 page=(original/"Start.html").read_text("utf8")
 db=json.loads(re.search(ex,page,re.S)[2])
 for e in db["episodes"]:
  if e["k"] in ("08","13"): e.update(json.loads((review/(e["k"]+".json")).read_bytes()))
 return page,db
def digest(p):
 with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def supply(home,quoted):
 rel=Path(unquote(quoted.split('#')[0]))
 assert not rel.is_absolute() and '..' not in rel.parts
 origin=home/rel
 target=dest/rel
 assert origin.is_file() and origin.resolve().is_relative_to(home.resolve()) and target.resolve().is_relative_to(dest.resolve())
 target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():
  assert target.samefile(origin) or digest(target)==digest(origin),target
 elif target.suffix=='.mp4' and os.getenv('MQ_HARDLINK')=='1':os.link(origin,target)
 else:shutil.copyfile(origin,target)
 return target
def check_movie(p,ep):
 q=json.loads(subprocess.check_output(["ffprobe","-loglevel","error","-show_entries","stream=codec_name,codec_type,width,height,r_frame_rate,duration,nb_frames:chapter=start_time:chapter_tags=title","-of","json",str(p)]))
 v,=[s for s in q["streams"] if s["codec_type"]=="video"]
 a,=[s for s in q["streams"] if s["codec_type"]=="audio"]
 assert (v['width'],v['height'],v['codec_name'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'h264','60/1',ep['frames']),v
 assert a['codec_name']=='aac' and abs(float(a['duration'])-ep['frames']/60)<0.07,a
 cc=q.get('chapters',[])
 assert len(cc)==len(ep['chapters']),(p,len(cc),len(ep['chapters']))
 for m,(frame,t) in zip(cc,ep['chapters']):
  assert abs(float(m['start_time'])*60-frame)<.1 and m['tags']['title']==t,(p.name,m,frame,t)
def marks(s):h,m,t,c=map(int,re.split('[:,]',s));return ((h*3600+m*60+t)*1000+c)*.06
def check_caption(sub,e):
 srt=[i.split('\n',2) for i in re.split(r'\n{2,}',sub.read_text('utf-8-sig').strip())]
 assert len(srt)==len(e["cues"]),(sub.name,len(srt),len(e["cues"]))
 prev=-1
 for (no,s,txt),(a,b,line) in zip(srt,e["cues"]):
  f,t=map(marks,s.split(" --> "))
  assert abs(f-a)<.1 and abs(t-b)<.1 and prev<=a<b<=e["frames"],(sub.name,s,prev,a,b)
  assert ''.join(txt.split())==''.join(line.split()),(sub.name,txt,line)
  prev=b
def ts(f):
 t=round(f/60)
 return f"{t//3600:02d}:{t//60%60:02d}:{t%60:02d}"
def add():
 page,db=info()
 dest.mkdir(exist_ok=True);proof.mkdir(exist_ok=True)
 records=[]; credits=[]; table=[]; hset=set()
 for e in db['episodes']:
  k=e["k"];base=review if k in ('08','13') else original
  p=supply(base,e["file"]);sub=supply(base,e["sub"])
  if e.get("practice"):supply(original,e["practice"])
  if e.get("example"):supply(original,e["example"][0])
  check_movie(p,e);check_caption(sub,e)
  fingerprint=digest(p)
  assert fingerprint not in hset
  hset.add(fingerprint)
  records.append({'k':k,'title':e['title'],'name':p.name,'duration':ts(e['frames']),'frames':e['frames'],'bytes':p.stat().st_size,'chapters':len(e['chapters']),'captions':len(e['cues']),'sha256':fingerprint,'srt_sha256':digest(sub)})
  print(k,p.name,e['frames'],flush=True)
  for offset,m,a in e['credits']:credits.append((p.name,ts(offset),m,a))
  for offset,title in e['chapters']:table.append((p.name,ts(offset),title))
 assert len(set(x[2].lower().strip() for x in credits))==len(credits)
 assert len(records)==len(hset)==len(list((dest/'分集').glob('*.mp4')))==len(list((dest/'分集字幕').glob('*.srt')))==27
 esc=json.dumps(db,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 new=re.sub(ex,lambda m:m[1]+esc+m[3],page,count=1,flags=re.S)
 new=new.replace('请连同「分集」和「分集字幕」文件夹一起移动','请一起移动这整个文件夹')
 (dest/'Start.html').write_text(new,'utf8')
 def write_csv(name,header,rows):
  with (dest/name).open('w',newline='',encoding='utf-8-sig') as f:
   w=csv.writer(f);w.writerow(header);w.writerows(rows)
 # Keep user edits to the URL table on rebuild.
 urls=dest/'27集上传清单.csv'
 if not urls.exists():
  write_csv(urls.name,['集数','上传文件','时长','字节数','SHA-256','视频链接'],[(f"第 {e['k']} 集",e['name'],e['duration'],e['bytes'],e['sha256'],'') for e in records])
 write_csv('分集配乐表.csv',['分集','起点','曲目','音乐人或说明'],credits)
 write_csv('分集章节表.csv',['分集','起点','内容'],table)
 total={key:sum(i[key] for i in records) for key in ('frames','bytes','captions','chapters')}
 total.update(titles=len(credits),duration=ts(total['frames']),episodes=len(records))
 (proof/'inventory.json').write_text(json.dumps(dict(total=total,items=records),ensure_ascii=False,indent=2),'utf8')
 (dest/'先读我.txt').write_text('Motiquies 分集教程  ·  本机审片\n\n双击 Start.html 选集、选章节。建议用 Edge 或 Chrome。移动时请保留整个目录。\n上传时选「分集」里的 27 个 MP4。正片已有画面字幕。「分集字幕」是单独上传字幕轨时用的文件，避免同时显示两份字幕。「分镜样片」不用上传。\n\n分集原片共 '+total['duration']+'。确认每集的公开播放链接后，可填进「27集上传清单.csv」最后一列。仅有播放页时，网页提供外部跳转。可直接播放且支持拖动的 MP4 链接可以按章节定位。不要提供含私人凭证或临时签名的链接。\n\n所有录音仅用于当前审片，公开上传前请确认音乐及相关素材的使用许可。保留原版的同时，请把需要二次编辑的视频另存为新文件。\n','utf-8-sig')
 print(total)
def decode():
 data=json.loads((proof/'inventory.json').read_bytes());f=proof/'decode.json'
 out=json.loads(f.read_bytes()) if f.exists() else {}
 for i in data['items']:
  p=dest/'分集'/i['name'];k=i['k']
  assert digest(p)==i['sha256']
  if out.get(k,{}).get('sha256')==i['sha256']: continue
  a=subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-stats_period','20','-progress','pipe:1','-threads','4','-i',str(p),'-map','0:v:0','-map','0:a:0','-fps_mode','passthrough','-f','null','-'],capture_output=True,check=True)
  frames=int(re.findall(rb'frame=(\d+)',a.stdout)[-1])
  assert frames==i['frames'] and b'progress=end' in a.stdout and not a.stderr,(i,frames,a.stderr)
  out[k]={'frames':frames,'sha256':i['sha256']}
  f.write_text(json.dumps(out,indent=2),'utf8');print(k,frames,flush=True)
 print('VERIFIED all',len(out),sum(e['frames'] for e in out.values()))
if __name__=='__main__':
 if '--decode' in sys.argv:decode()
 else:add()
