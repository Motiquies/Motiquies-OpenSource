"""Assemble the replacement chapters from the original video parts, without editing their masters."""
import re,os,sys,json,hashlib,subprocess as sp,copy,tempfile,shutil,math
from pathlib import Path as P
from urllib.parse import unquote
import numpy as np
import soundfile as sf
import logfilm as film
import savecopy, layout, trail_mix as tm
from atlas_stage import start
D=film.D
work=film.PART
out=film.DST
mapp=P(os.environ['MAP'])
rise=P(os.environ['MQ_VOICE_EDIT']).resolve(strict=True)
tunes=P(os.environ['MQ_EXTRA_MUSIC']).resolve(strict=True)
cfg=json.loads((mapp/'trails.local.json').read_bytes())
music13=film.music('13')
if music13:
 music13=music13+[savecopy.second,201.78,.294,1.0]
def srt2f(a):
 h,m,s,v=map(int,re.split('[:,]',a))
 return ((h*60+m)*60+s)*60+round(v*.06)
def srt(t):
 sec,ms=divmod(round(t*1000/60),1000)
 return '%02d:%02d:%02d,%03d'%(sec//3600,(sec//60)%60,sec%60,ms)
def opensrt(p):
 blocks=re.split(r'\r?\n\r?\n',p.read_text('utf-8-sig').strip())
 return [[srt2f(b[1][:12]),srt2f(b[1][-12:]),''.join(b[2:])]for a in blocks if (b:=a.splitlines())]
def writesrt(p,cues):
 st='\n\n'.join(f'{i+1}\n{srt(a)} --> {srt(b)}\n{v}'for i,(a,b,v)in enumerate(cues))
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(st+'\n','utf-8-sig')
 assert opensrt(p)==[[a,b,v.replace('\n','')]for a,b,v in cues]
def run(*argv):
 sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,argv)],check=True)
def probe(p,sections='stream=codec_name,codec_type,sample_rate,channels,r_frame_rate,width,height,nb_frames,duration,profile,pix_fmt,level,time_base,color_space,extradata_hash'):
 return json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_data_hash','sha256','-show_entries',sections,'-of','json',str(p)]))['streams']
def note(path,d):
 path.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n','utf8')
def validate(p,frames):
 a=probe(p)
 assert len(a) in (2,3) and all(q["codec_type"]=="data" and q["codec_name"]=="bin_data" for q in a[2:]) and [a[0][k]for k in ['width','height','r_frame_rate','codec_name','nb_frames']]==[1920,1080,'60/1','h264',str(frames)],a
 assert a[1]['codec_name']=='aac' and a[1]['channels']==2 and int(a[1]['sample_rate'])==48000
 assert abs(float(a[1]['duration'])-frames/60)<.025 and abs(float(a[0]['duration'])-frames/60)<.002,(a,frames)
 return a
def ep(n):
 o=copy.deepcopy(next(x for x in film.registry['episodes'] if x['k']==n))
 if n=='13':
  folder=film.MASTER; initial=7083;old=1022;take='06.mp4'
  o['related']=['10A','13A']
  o['tags']+=' 安卓 hrr hs_err_pid 更新失败 自动更新 .motiquies-update events.log support.log 复制 下载 隐藏文件 反馈指南 Zalith'
  adds=[('android-log-session.mp4',film,4560,[(0,'安卓 · 从 Zalith 打开版本文件夹'),(10.5,'打开「显示隐藏文件」'),(22.95,'闪退报告 · 找 hs_err_pid 开头的日志'),(41.35,'更新失败 · 打开 .motiquies-update'),(47.06,'查看 events.log'),(60.99,'查看 support.log')]),('docs-copy.mp4',savecopy,savecopy.length,savecopy.cuts)]
  title='13-安卓闪退与更新日志实拍'
  newmusic=music13
 else:
  assert n=='08'
  import mobilev
  initial=8462;old=878;take='08.mp4';folder=rise/'work/card-film/08'
  p=json.loads((folder/'assembly/edit.json').read_bytes())
  o.update(frames=p['frames'],chapters=p['chapters'],cues=opensrt(rise/'preview'/unquote(o['sub'])))
  o['tags']+=' 安卓 自定义 移动按键 语音聊天 麦克风 声音 V F1 静音 布局 Zalith'
  adds=[('android-control.mp4',layout,layout.length,layout.cuts),('mobile-v.mp4',mobilev,mobilev.length,mobilev.cuts)]
  title='08-安卓调整按键与添加语音键实拍';newmusic=mobilev.song
 mix=json.loads((folder/'assembly/mix.json').read_bytes())['plan']
 assert mix['frames']==o['frames']
 end=initial+old; added=sum(t[2]for t in adds);delta=added-old
 def move(t):
  assert not initial<=t<end,t
  return t+delta if t>=end else t
 ch=[[move(t),v] for t,v in o['chapters'] if not initial<=t<end]
 # A cue may end on the cut. No partial legacy cues may survive the insert.
 cues=[]
 for a,b,v in o['cues']:
  if initial<=a<end:
   assert b<end,(b,v)
   continue
  if a<initial:assert b<=initial,(b,v)
  cues.append([move(a),move(b) if b!=initial else initial-1,v])
 f=start(n)
 f.length=o['frames']+delta;f.prelude=0;f.finish=move(mix['finish'])
 keypath=[k for j,k in enumerate(f.path)if n!='08' or j not in (10,11)]
 assert len(keypath)==len(mix['actions'])
 f.intimes={k:move(t) for k,t in zip(keypath,mix['actions'])if not initial<=t<end}
 f.points=[(t,'') for t in f.intimes.values()]
 f.insert_foley=[(move(a),b,v) for a,b,v in mix.get('insert_foley',[]) if not initial<=a<end]
 pos=initial
 for part,m,lenf,marks in adds:
  ch.extend([[pos+round(t*60),v]for t,v in marks])
  for i,sq in enumerate(m.steps):
   nexttime=round(m.steps[i+1][0]*60)if i+1<len(m.steps)else lenf
   cues.append([pos+round(sq[0]*60),pos+nexttime-2,sq[-2]+'\n'+sq[-1]])
  f.insert_foley.append((pos+3,'page',.044))
  for e in m.events:
   when=int(round(60*np.interp(e['t'],[b for a,b in m.times],[a for a,b in m.times])))
   f.insert_foley.append((pos+when,'brush' if isinstance(e['loc'][0],list)else 'tap',.047))
  pos+=lenf
 ch.sort();cues.sort();assert all(a<b for (a,v),(b,w) in zip(ch,ch[1:]))
 assert all(a<b<=c for (a,b,v),(c,d,w)in zip(cues,cues[1:])),[(z,x)for z,x in zip(cues,cues[1:])if z[1]>x[0]]
 assert max(x[1]for x in cues)<f.length
 o.update(chapters=ch,cues=[[a,b,v.replace('\n','')] for a,b,v in cues],frames=f.length)
 if not newmusic:raise ValueError("Supply the local credit sheet for episode "+n)
 name,artist,recording,digest,at,dur,gain,spd=newmusic
 assert name not in [v[1]for m in film.registry['episodes']for v in m['credits']]
 o['credits'].append([round(at*60),name,artist])
 oldcuts=mix['tracks']
 for c in oldcuts:c.pop('hold',None)
 if n=='13':
  assert abs(f.length/60-at-dur)<.3
  oldcuts[0].update(duration=at+4.1,speed=1.011,fadeOut=3.6)
 else:
  stop=oldcuts[-1]['start']+oldcuts[-1]['duration']
  assert .6<=stop-at<=6.5,stop-at
  oldcuts[-1].update(fadeOut=stop-at)
  assert abs(f.length/60-at-dur)<1.5
 addtrack=dict(sourceIn=0,fadeIn=3.9 if n=='13' else max(.9,stop-at-.15),fadeOut=1.13,speed=spd,gain=gain,start=at,duration=dur,id='added'+n)
 files={k:mapp/cfg['inputs'][k]['file'] for k in [c['id']for c in oldcuts]+list(cfg['effects'].values())}
 for k,path in files.items():assert film.sha(path)==cfg['inputs'][k]['sha256'].lower(),k
 files[addtrack['id']]=(tunes/recording).resolve(strict=True)
 if not files[addtrack['id']].is_relative_to(tunes):raise ValueError('Outside audio directory')
 assert film.sha(files[addtrack['id']])==digest.lower()
 plan=dict(effects=cfg['effects'],resolved=files,cuts={n:oldcuts+[addtrack]},trimDb={n:cfg['trimDb'][n]})
 loc=work/n;loc.mkdir(exist_ok=True,parents=True)
 return dict(n=n,f=f,o=o,plan=plan,folder=folder,initial=initial,take=take,old=old,added=added,delta=delta,adds=adds,cues=cues,ch=ch,loc=loc,title=title)
def audio(item):
 n=item['n'];f=item['f'];loc=item['loc'];plan=item['plan']
 spec=dict(edition='352-'+n,duration=f.length,start=item['initial'],insertion=item['added'],finish=f.finish,effects=f.insert_foley,cuts=plan['cuts'][n],sources={k:film.sha(v)for k,v in plan['resolved'].items()},trim=plan['trimDb'][n],implementation=[film.sha(P(tm.__file__)),film.sha(P(__file__))])
 stamp=loc/'plan.json'
 dst=loc/'audio.m4a'
 if dst.exists()and stamp.exists():
  old=json.loads(stamp.read_bytes())
  if json.loads(json.dumps(spec))==old.get('spec') and film.sha(dst)==old['sha256']:return dst
 with tempfile.TemporaryDirectory(dir=loc)as td:
  wav=tm.make_mix(f,plan,P(td))
  levels=[]
  with sf.SoundFile(str(wav))as source:
   assert source.frames==f.length*800
   for arr in source.blocks(blocksize=48000,dtype='float32'):
    levels.append([round(float(abs(arr).max()),6),round(10*math.log10(float(np.mean(arr*arr))+1.e-12),2)])
  run('-i',wav,'-map','0:a','-ar','48000','-c:a','aac','-b:a','224k','-movflags','+faststart',dst)
 print(n,'duration',f.length,'peak',max(levels),'handoff',levels[int(spec['cuts'][-1]['start'])-2:int(spec['cuts'][-1]['start'])+8],flush=True)
 note(stamp,dict(spec=spec,levels=levels,sha256=film.sha(dst)))
 return dst
def concat(item):
 src=item['folder'];lenf=item['f'].length
 reading=(src/'parts.ffconcat').read_text('utf8')
 files=[];section=[];pos=0
 for name,dur in re.findall(r"file '(.+?)'\s+duration ([\d.]+)",reading):
  frames=round(60*float(dur))
  if name==item['take']:
   assert frames==item['old']and pos==item['initial']
   section=[(work/part,n) for part,_,n,_ in item['adds']]
   files+=section
  else:files.append((src/name,frames))
  pos+=frames
 assert sum(n for _,n in files)==lenf
 parameters=set()
 for src,n in files:
  st=probe(src)[0]
  assert int(st['nb_frames'])==n and st['width']==1920 and st['height']==1080 and st['time_base']=='1/15360',(src,n,st)
  parameters.add(st['extradata_hash'])
 def cc(segments,suffix):
  file=item['loc']/('join'+suffix+'.ffconcat')
  line='ffconcat version 1.0\n'
  for path,frames in segments:
   assert "'" not in path.as_posix()
   line+=f"file '{path.as_posix()}'\nduration {frames/60:.10f}\n"
  file.write_text(line,'utf8',newline='\n')
  return file
 return cc(files,''),cc(section,'-example'),str(int(len(parameters)>1))
def chapter(loc,chap,nf,what):
 f=loc/('chapters'+what+'.txt')
 text=';FFMETADATA1\n'
 for (a,v),(b,w)in zip(chap,chap[1:]+[[nf,'']]):
  assert not set(v).intersection('#;\\=\n')
  text+=f'[CHAPTER]\nTIMEBASE=1/60\nSTART={a}\nEND={b}\ntitle={v}\n'
 f.write_text(text,'utf8',newline='\n')
 return f
def mux(item,track):
 init=item['initial'];added=item['added'];o=item['o'];loc=item['loc'];n=item['n'];until=init+added
 full,part,conv=concat(item)
 print('MP4 parameter update',conv,flush=True)
 report={}
 for subset,entry in enumerate((full,part)):
  file=(out/unquote(o['file']))if not subset else out/(item['title']+'.mp4')
  subtitle=(out/unquote(o['sub']))if not subset else file.with_suffix('.zh-CN.srt')
  if not all(p.resolve().is_relative_to(out.resolve()) for p in (file,subtitle)):raise ValueError('Outside review directory')
  file.parent.mkdir(parents=True,exist_ok=True)
  frames=added if subset else o['frames']
  info=chapter(loc,([[a-init,v]for a,v in item['ch'] if init<=a<until] if subset else item['ch']),frames,str(subset))
  add=['-ss',f'{init/60:.10f}','-t',f'{added/60:.10f}']if subset else []
  codecs=['-c:v','copy','-c:a','aac','-b:a','224k','-af',f'afade=in:st=0:d=1.14,afade=out:st={added/60-1.66}:d=1.58']if subset else ['-c','copy']
  tmp=loc/('take'+str(subset)+'.mp4')
  run('-f','concat','-safe','0','-auto_convert',conv,'-i',entry,*add,'-i',track,'-f','ffmetadata','-i',info,'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2',*codecs,'-metadata','title=Motiquies · '+(item['title'] if subset else n+' '+o['title']),'-video_track_timescale','15360','-movflags','+faststart',tmp)
  props=validate(tmp,frames)
  tmp.replace(file)
  writesrt(subtitle,[[a-init,b-init,v]for a,b,v in item['cues'] if init<=a<until]if subset else item['cues'])
  report[file.name]=dict(sha256=film.sha(file),sub=film.sha(subtitle),bytes=file.stat().st_size,frames=frames,streams=props)
  print('OK',file,frames,flush=True)
 note(loc/'render.json',report);note(out/(n+'.json'),o)
if __name__=='__main__':
 task=ep(sys.argv[1]);track=audio(task)
 if 'mix' not in sys.argv:mux(task,track)
