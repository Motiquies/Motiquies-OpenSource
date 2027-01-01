"""The same instance, one operation at a time. Do not imply an unrecorded button press."""
from follow_real import *
from render import writer
from pathlib import Path
import os,subprocess,wave,sys,json,math
INTRO=12.8
JUMP=2.8
TRACK=[
 ('choose',18.8,'01     选中出错的实例',[
   (0,'先别重新开游戏。打开你平时用的 PCL。','重开可能覆盖这次的运行记录'),
   (3.55,'点左下方「版本选择」，等列表加载完。','演示使用已有的便携版'),
   (8.7,'找到你刚才启动的那一份 Motiquies。','安装了几份，就先分清是哪一份'),
   (13.65,'点这一行回到首页。看「启动游戏」下面的名字。','先别点「启动游戏」')]),
 ('place',22.,'02     找到版本文件夹',[
   (0,'这里选的每一份游戏，叫一个「实例」。','不同实例的设置和日志可能分开放'),
   (4.9,'切换账号不会帮你找到文件。保持原账号就好。','画面使用演示账号，不用照着填写'),
   (9.9,'旧实例名可能带版本号。新安装的通常只叫 Motiquies。','实际游戏版本看游戏主菜单'),
   (13.9,'在「启动游戏」的下方，点右侧「版本设置」。','这里还没打开游戏'),
   (17.,'在「快捷方式」里，点「版本文件夹」。','接下来换到另一份练习目录演示')]),
 ('logs',9.5,'03     进入 logs',[
   (0,'这里换用「文档」里的练习实例。你的目录可能在别的盘。','Windows 10 实拍  ·  两份素材在此切换'),
   (4.25,'双击 logs。看地址栏，最右边多了一层 logs。','你已经进到存放日志的文件夹里')]),
 ('hidden',9.1,'04     只看到 latest 时',[
   (0,'这里只写着 latest。点上方「查看」。','如果已经看到 latest.log，直接看修改日期'),
   (3.26,'勾选「文件扩展名」。再看刚才那一行。','Windows 10  ·  只改变文件名的显示方式'),
   (6.7,'末尾多出了 .log，文件还是同一个。','不用重命名，也不用自己补后缀')]),
 ('date',7.6,'05     核对时间',[
   (0,'单击 latest.log，顺着选中行看「修改日期」。','这是最近一次运行时写下的记录'),
   (3.83,'时间和出错时对不上，先检查是否选错了实例。','也可能是在出错后又启动过一次')]),
 ('back',17.36,'06     返回原位置',[
   (0,'点地址栏左边的向上箭头，回到上一级。','看右端的 logs 怎样消失'),
   (4.,'现在 logs 又出现在列表里。刚才的文件还在里面。','返回上一层不会移动或删除文件'),
   (8.6,'点地址栏空白处，就能看见这台电脑上的完整路径。','每台电脑存放的位置都可能不同'),
   (13.,'求助前检查日志副本，遮住隐私。别只发这串地址。','对方打不开你电脑里的路径')])]
STEPS=[
 Stop('choose',0,0,'选择游戏实例','打开 PCL 的版本列表','01'),
 Stop('place',1,0,'打开版本文件夹','从版本设置进去','02'),
 Stop('logs',2,0,'进入 logs','先看文件名','03'),
 Stop('visible',3,-.5,'已看到 latest.log','跳过下方的显示设置','04  直接看时间'),
 Stop('hidden',3,.5,'只看到 latest','先显示文件扩展名','04  多做一步',1),
 Stop('date',4,0,'核对修改日期','和出错时间对一对','05'),
 Stop('back',5,0,'回到上一级','看看文件放在哪儿','06')]
LINKS=[('choose','place'),('place','logs'),('logs','visible'),('logs','hidden'),('visible','date'),('hidden','date'),('date','back')]
VIEW=(0,0,1920,913)
def raw(step,t):
    if step=='choose':
        return ('rchoose',t) if t<11 else ('rplayer',t-11)
    if step=='place':return 'rplayer',7.8+t
    return 'rclogsall',dict(logs=0,hidden=9.5,date=18.6,back=26.2)[step]+t
def camera(name,t):
    if name=='rchoose':return arrival([(0,960,540,1920),(.52,960,540,1920),(2.25,951,523,1205),(2.8,951,523,1205),(3.82,737,663,652),(4.62,737,663,652),(5.98,955,483,1073),(7.94,955,483,1073),(9.4,1077,399,647)],t)
    if name=='rplayer':return arrival([(0,1077,399,647),(3.94,1077,399,647),(5.72,946,522,1160),(7.19,946,522,1160),(8.47,795,620,825),(10.9,795,620,825),(12.5,950,519,1147),(16.8,950,519,1147),(18.43,731,677,516),(22.38,731,677,516),(23.93,980,519,1110),(24.37,980,519,1110),(25.91,921,633,621),(28.77,921,633,621),(29.8,898,651,476)],t)
    return arrival([(0,960,540,1920),(1.64,542,268,1080),(2.21,542,268,1080),(3.7,309,384,535),(4.83,309,384,535),(5.97,375,153,737),(7.91,375,153,737),(9.13,231,120,444),(10.9,231,120,444),(12.15,613,112,429),(14.3,613,112,429),(15.6,285,153,464),(18.8,285,153,464),(20.19,419,165,668),(23.77,419,165,668),(25.57,230,119,460),(27.45,230,119,460),(29.16,525,271,1045),(32.4,525,271,1045),(34.79,432,180,749),(36.19,432,180,749),(38.32,287,105,497),(42.1,287,105,497),(43.56,541,271,1082)],t)

HINTS={
 'rchoose':[(1.65,4.25,(548,722,123,34)),(6.29,10.94,(864,360,260,68))],
 'rplayer':[(.03,3.94,(864,360,260,68)),(5.5,9.4,(607,689,115,18)),(17.86,20.74,(607,689,115,18)),(21,22.92,(682,723,124,34)),(24.93,29.77,(716,642,137,35))],
 'rclogsall':[(1.99,5.46,(178,393,61,17)),(5.89,8.51,(571,55,45,20)),(8.4,9.45,(178,181,65,18)),(10.09,11.28,(166,29,40,17)),(12.22,13.97,(658,85,91,17)),(15.67,18.54,(228,181,28,18)),(19.17,20.93,(178,181,81,18)),(21.05,24.54,(433,181,111,18)),(25.5,27.08,(83,55,18,18)),(28.31,30.2,(448,54,123,20)),(30.34,32.88,(177,392,62,19)),(34.14,35.56,(609,55,107,19)),(37,42.14,(117,56,266,18))]}

class Walk:
    def __init__(self):
        self.timeline=[];self.frames=round(INTRO*60)
        for j,(k,d,_,_) in enumerate(TRACK):
            if j:self.frames+=round(JUMP*60)
            self.timeline.append(self.frames)
            self.frames+=round(d*60)
        self.total=self.frames/60
        self.chapters=[(0,'本段路线')]+[(n,TRACK[k][2].split(maxsplit=1)[-1].strip()) for k,n in enumerate(self.timeline)]
        self.subs=[(0,round((INTRO-1.7)*60),'先选对游戏。两条路线只走一条，最后核对同一份日志。')]
        for j,(k,d,label,cues) in enumerate(TRACK):
            for a,(start,text,note) in enumerate(cues):
                u=self.timeline[j]
                end=cues[a+1][0] if a+1<len(cues) else d
                self.subs.append((u+round(start*60),u+round(end*60),text+'\n'+note))
        if os.environ.get('MQ_PLAN_ONLY')=='1':return
        self.rolls=Rolls()
        ph={}
        for k,name,t,rect in [
            ('choose','rchoose',0,(0,0,1920,1080)),
            ('place','rplayer',27.93,(670,536,453,255)),
            ('logs','rclogsall',4.98,(126,295,320,180)),
            ('visible','rclogsall',21.25,(151,121,258,145)),
            ('hidden','rclogsall',13.49,(504,28,297,167)),
            ('date','rclogsall',24,(414,81,223,125)),
            ('back','rclogsall',38.65,(41,5,391,220))]:
            ph[k]=cut(self.rolls.read(name,t),*rect)
        self.route=Route('13  ·  电脑篇','从启动器找到游戏日志',STEPS,LINKS,ph,'PCL   /   Windows 10','先选对游戏。两条路线只走一条，最后核对同一份日志。')
        self.posters={}
        for i,(key,d,_,_) in enumerate(TRACK):
            for end,ts in [(False,0.),(True,d-1/60)]:
                b,s,c=surface()
                self.picture(c,i,ts,False)
                # The interstitial is live footage too. Keep its lower edge free of empty text bars.
                key,d,label,cues=TRACK[i]
                st,msg,note=findcue(cues,ts)
                band(c,label,msg,note,ts/d,1.0,accent=AQUA if i!=3 else 0xff8ddfff)
                self.posters[(i,end)]=native(b)
    def picture(self,c,j,t,captions=True):
        key,d,label,cues=TRACK[j]
        name,a=raw(key,t); im=self.rolls.read(name,a)
        c.clear(DEEP)
        c.save();rc(c,*VIEW)
        remap=lens(c,im,camera(name,a),VIEW)
        if captions:
            for t0,t1,clip in HINTS[name]:
                if t0<=a<=t1:trace(c,remap(*clip),a,t0,t1)
        c.restore()
        if captions:
            st,msg,tiny=findcue(cues,t)
            band(c,label,msg,tiny,t/d,t-st,accent=AQUA if j!=3 else 0xff8ddfff)
    def draw(self,c,frame):
        if frame<self.timeline[0]:
            self.route.paint(c,frame/60,INTRO,into=self.posters[0,False])
            return
        j=bisect_right(self.timeline,frame)-1
        tm=(frame-self.timeline[j])/60
        key,d,_,_=TRACK[j]
        if tm<d or j==len(TRACK)-1:self.picture(c,j,tm)
        else:
            self.route.jump(c,key,TRACK[j+1][0],tm-d,JUMP,self.posters[j,True],self.posters[j+1,False])
    def close(self):self.rolls.close()
def srtclock(f):
    mins,frac=divmod(round(f*1000/60),60000)
    return f'{mins//60:02}:{mins%60:02}:{frac//1000:02},{frac%1000:03}'
def dump(out,subs):
    out.write_text('\n\n'.join(str(j+1)+'\n'+srtclock(a)+' --> '+srtclock(b)+'\n'+msg for j,(a,b,msg) in enumerate(subs))+'\n',encoding='utf-8-sig')
def meta(dest,chapters,frames):
    raw=';FFMETADATA1\n'
    for j,(f,title) in enumerate(chapters):
        raw+=f'[CHAPTER]\nTIMEBASE=1/60\nSTART={f}\nEND={chapters[j+1][0] if j+1<len(chapters) else frames}\ntitle={title}\n'
    dest.write_text(raw,encoding='utf8')
def fx(out,root,film):
    # Excerpts of the existing non-musical switching and paper Foley. No loops or new score.
    x=np.zeros((film.frames*800,2),dtype='float32')
    def clean_sample(name):
        with wave.open(str(root/(name+'.wav')),'rb') as r:
            assert (r.getnchannels(),r.getframerate(),r.getsampwidth())==(2,48000,2)
            return np.frombuffer(r.readframes(r.getnframes()),'int16').reshape((-1,2)).astype(np.float32)/32768.
    def accent(source,t,start,dur,level):
        l=round(t*48000);a=round(start*48000);length=round(dur*48000)
        p=source[a:a+length].copy()
        p*=np.sin(np.pi*np.linspace(0,1,len(p))[:,None])**.66
        strength=max(0.00003,abs(p).max());x[l:l+len(p)]+=p*min(level/strength,2.0)
    p=clean_sample('paper');k=clean_sample('keys')
    for i,n in enumerate(film.timeline):accent(p,n/60-1.51,.52+i*.96,1.12,.17)
    for i,t in enumerate([.8,3.4,6.35,INTRO+4.1,INTRO+11+4.05,film.timeline[1]/60+15.,film.timeline[2]/60+4.8,film.timeline[3]/60+1.38,film.timeline[3]/60+4.31,film.timeline[4]/60+4.33,film.timeline[5]/60+.59,film.timeline[5]/60+9.51]):
        accent(k,t-.10,i*1.6,.23,.125)
    with wave.open(str(out),'wb') as f:
        f.setparams((2,2,48000,len(x),'NONE',''))
        f.writeframes((np.clip(x,-1,1)*32767.).astype('int16').tobytes())
def export(work,dl,local):
    work.mkdir(exist_ok=True,parents=True);dl.mkdir(exist_ok=True,parents=True)
    film=Walk()
    name='从启动器找到游戏日志'
    finish=dl/(name+'.mp4')
    assert not finish.exists()
    mute=work/'clip.mp4'; wav=work/'fx.wav';chs=work/'chapters.txt'
    meta(chs,film.chapters,film.frames)
    fx(wav,local,film)
    if not mute.exists():
        o=writer(mute,4,'16','veryfast')
        b,s,c=surface()
        try:
            for i in range(film.frames):
                film.draw(c,i);o.stdin.write(b.data)
                if i%600==0:print(f'{i}/{film.frames}',flush=True)
        finally:
            o.stdin.close();film.close()
        assert o.wait()==0
    assert int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',mute]).strip())==film.frames
    subprocess.run(['ffmpeg','-v','error','-n','-i',mute,'-i',wav,'-f','ffmetadata','-i',chs,'-map','0:v','-map','1:a','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',finish],check=True)
    dump(finish.with_suffix('.srt'),film.subs)
    subprocess.run(['ffmpeg','-xerror','-v','error','-i',finish,'-threads','3','-f','null','-'],check=True)
    print(finish.name,film.frames,film.total)
if __name__=='__main__':export(Path(os.environ['RET'])/'walk-01',Path(os.environ['DEL'])/'分镜样片',Path(os.environ['MAP']))
