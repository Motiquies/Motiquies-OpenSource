"""Editorial visuals for the audience edition. Keep real recordings on their original clock."""
import quiet
from pen import *
from trail_plan import G, ITEMS, select, FILMS
import folio as mat
import sequences, series_edit, cinema, silent
from director import Play, subtitle
from trail_map import icon, TEAL, BLUE, PLUM, AMBER
from choreography import glide, arrive, words
import dataclasses

# A label and a physical landmark are paired. There are no simulated dialogs.
VISUALS={
    'practice': ('folder bin restore','练习文件夹|多出来的副本|删错后还原','先打开看一眼|核对后再移走|原来的位置'),
    'whyupdate': ('desktop update check','从原来的入口启动|主菜单左下角|和官网一致','保留原游戏|看 Motiquies 后的版本|照常进服'),
    'switch': ('update desktop warning','还在过渡|按提示重开游戏|连续失败','先看目标版本|一直选同一个实例|看 10A'),
    'updated':('connect restore','回到原来的世界|正常退出再启动','熟悉的玩家名|核对资料再清理'),
    'failed':('desktop update warning','名称没变|没看见更新|有进度但中断','进游戏看版本|检查自动更新开关|留好提示和记录'),
    'fallback':('restore update folder','保护原来的文件|解决原因后重试|没有重试按钮','回退时先留证|只在失败后出现|在新游戏里导入'),
    'identify':('folder check','从启动器找目录|记住完整位置','找到正在玩的那一份|旧名字也可能在用'),
    'verifycopy':('play restore','重新启动|另一份能恢复的备份','实际检查资料|需要时可以找回'),
    'bin':('download bin','同一份重复下载|回收站','先关掉已打开的文件|看清提示再确认'),
    'phonebin':('phone zip','手机文件管理|核对多余的下载','应用已能运行|只处理不需要的副本'),
    'backout':('restore check','找回误删文件|最后释放空间','先核对原位置|只选自己的多余副本'),
    'download':('web download','浏览器下载中|下载完才报错','中国线路或备用线路|看是谁在提示'),
    'report':('play chat','记下当时的操作|提供这一次的记录','告诉大家怎样重现|分享前检查隐私'),
}
def rail(pl,c,fr):
    i=pl.i
    j,age,dur=cinema.where(i,fr)
    t=fr/60
    key=i.interlude
    shapes,labels,notes=VISUALS[key]
    labels=labels.split('|')
    notes=notes.split('|')
    shapes=shapes.split()
    assert len(shapes)==len(labels)==len(notes)==len(i.sub)
    mat.bed(c,i.ch,t)
    mat.head(c,i,i.heading,'','', '对照一下', t)
    # Portrait and landscape captures are never stretched. Only these illustrations float.
    three=len(notes)==3
    w=548 if three else 742
    gap=58 if three else 83
    start=(W-w*len(labels)-gap*(len(labels)-1))*.5
    for row,title in enumerate(labels):
        u=arrive(t,0.08+0.105*row,0.58)
        if u<0.003:continue
        a=arrive((fr-i.local[row])/60,0.04,0.58)
        b=arrive((fr-i.local[row+1])/60,0.04,0.44) if row+1<len(notes) else 0
        on=a*(1-b)
        accent=AMBER if shapes[row] in ('warning','bin') else (TEAL,BLUE,PLUM)[row]
        x=start+row*(w+gap)
        y=259+45*(1-u)-34*on
        h=472
        mid=x+w*.5
        if row:
            a1=arrive(t,row*.11,.75)
            curve(c,[(x-gap-7,490),(x+7,490)],alpha(accent,.37),6,a1)
        mat.card(c,x,y,w,h,40,white,u,1+0.85*on)
        box(c,x,y,w,h,40,None,accent,4,0.95*u*on)
        box(c,x+35,y+31,102,58,18,alpha(mat.pair(accent,white,.89),u))
        centered(c,str(row+1).zfill(2),x+86,y+60,34,accent,'Bold',92,u)
        if b:icon(c,'check',x+w-65,y+60,TEAL,b,.86)
        dy=y+171+9*(1-u)
        box(c,mid-94,dy-94,188,188,74,alpha(mat.pair(accent,white,.94-on*.06),u))
        icon(c,shapes[row],mid,dy,accent,u,1.78+.24*on)
        words(c,tx,t,title,mid,y+344,53,mat.deep,'Bold','c',w-62,op=u,wait=.15+row*.1,lift=12)
        words(c,tx,t,notes[row],mid,y+411,37,accent,'Medium','c',w-52,op=u,wait=.22+row*.1,lift=9)
        if on>.003:
            f=glide((fr-i.local[row])/(i.durs[row]*.94))
            box(c,x+72,y+h+37,(w-144),9,4,alpha(mat.pair(accent,white,.81),on))
            box(c,x+72,y+h+37,max(9,(w-144)*f),9,4,alpha(accent,on))
    return False

def note_icon(i,item):
    s=''.join((item.title,item.label,item.tag))
    for token,ico in [('卸载','bin'),('风险','warning'),('警告','warning'),('停止','warning'),('隔离','safety'),
        ('保留','restore'),('备份','restore'),('目录','folder'),('下载','download'),('浏览器','web'),
        ('网','web'),('解压','zip'),('ZIP','zip'),('指令','chat'),('语音','chat'),('手机','phone'),('更新','update')]:
        if token in s:return ico
    return 'check' if i.episode in ('01A','02B') else 'play'

def companion(c,i,t,note,duration):
    if not hasattr(i,'episode'):
        return standard(c,i,t,note,duration)
    # Two different rhythms. Brief direct cues retain the larger, existing label.
    if not (i.episode in ('01A','02B','10','10A','10B','11','12','13') or i.which[1]%2==0):
        return standard(c,i,t,note,duration)
    ico=note_icon(i,note)
    hue=AMBER if ico in ('warning','bin','safety') or note.tag in ('先停一下','隐私提示','请留意','不要发送') else mat.accents[i.ch]
    t0=arrive(t,0,.45)
    if t0<.003:return
    x=1240+30*(1-t0)
    y=178+18*(1-t0)
    w=612
    mat.card(c,x,y,w,178,32,white,t0,1.2)
    box(c,x+30,y+34,106,106,33,alpha(mat.pair(hue,white,.91),t0))
    icon(c,ico,x+83,y+87,hue,arrive(t,.05,.46),1.15)
    words(c,tx,t,note.title,x+159,y+66,36,hue,'Medium','l',427,op=t0,wait=.05,lift=7)
    words(c,tx,t,note.label,x+159,y+137,51,mat.deep,'Bold','l',427,op=t0,wait=.14,lift=10)
    lines=[p for p in note.lines if p]
    height=min(128,415/max(1,len(lines)))
    for k,s in enumerate(lines):
        wait=.16+.1*k
        a=arrive(t,wait,.45)
        if a<.003:continue
        r=y+206+k*(height+9)+(1-a)*21
        mat.card(c,x,r,w,height-7,23,white,a,.72)
        cy=r+(height-7)*.5
        box(c,x+30,cy-16,12,32,6,alpha(hue,a))
        words(c,tx,t,s,x+68,cy+14,38,mat.deep,'Medium','l',518,op=a,wait=wait,lift=8)
standard=sequences.layout_note

class Trail(Play):
    def draw(self,b,c,fr):
        from atlas_extensions import render_extension
        if render_extension(self,b,c,fr):return
        if getattr(self.i,'episode','')=='01A' and (self.i.index,cinema.where(self.i,fr)[0]) in {(28,3),(28,4),(34,2),(34,3),(34,4),(34,5)}:
            from repair_browser import browser
            c.clear(white)
            c.save()
            try:browser(self,c,fr)
            finally:c.restore()
            subtitle(c,self.i,fr,False)
        elif getattr(self.i,'motion','') or getattr(self.i,'retake',''):
            from review_motion import direct
            c.clear(white)
            c.save()
            try: direct(self,c,fr)
            finally: c.restore()
            subtitle(c,self.i,fr,False)
        elif hasattr(self.i,'interlude'):
            c.clear(white)
            c.save()
            try: dark=rail(self,c,fr)
            finally:c.restore()
            subtitle(c,self.i,fr,dark)
        else:
            super().draw(b,c,fr)

def activate(key):
    f=select(key)
    if key=='01A':
        import labfilm
        for n,(a,b) in enumerate([(64.45,71.6),(71.6,78.2),(149.7,157.1),(159.45,168.7),(171.8,183.1)]):
            curr=labfilm.notes[3,36][n]
            labfilm.notes[3,36][n]=(dataclasses.replace(curr[0],begin=a,end=b),*curr[1:])
    series_edit.Play=Trail
    sequences.layout_note=companion
    # Original captures are labelled as such. The surrounding labels describe current defaults.
    for m,e in enumerate(sequences.ANNOTATIONS[9,11]):
        if 'F9' in e.title:sequences.ANNOTATIONS[9,11][m]=dataclasses.replace(e,title=e.title.replace('F9','V'))
    mat.SHOW_NO=f.key
    mat.header_image.cache_clear()
    return f

def run(key):
    if key == '00':
        from pathlib import Path
        from overture import render0
        source = Path('parts/C00.mp4')
        if not source.is_file():
            raise FileNotFoundError('Render the opening using render.py open first')
        if Path('parts/series/S00.mp4').exists():
            raise FileExistsError('Use a fresh stage for an alternate opening')
        select('00')
        render0()
        silent.pack('00')
        return
    f=activate(key)
    series_edit.stream(f,f.path,True,True,'S')
    silent.pack(key)

if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:run(k)
