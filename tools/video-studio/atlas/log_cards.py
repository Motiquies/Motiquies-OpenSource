"""A route that actually opens into the original paper treatment.
Footage, the check, and the subtitle have separate, stable surfaces.
"""
from log_walk import *
import folio as mat
from choreography import arrive
from review_motion import progress
from route_motion import Route
# 16:9 screen plus two companion cards. No synthetic OS windows are drawn.
VIEW=(63,146,1280,720)
CUE=(
 (('先留现场','暂时别重开','先做什么'),('版本选择','等列表加载好','在哪里'),('认准这份游戏','看完整名称','怎么认'),('回到首页','检查按钮下方','怎么认')),
 (('一份游戏','一个实例','小知识'),('只查日志','不用切账号','别走错'),('安装时的名字','可以一直不变','看版本'),('版本设置','启动按钮右下方','在哪里'),('版本文件夹','从快捷方式打开','在哪里')),
 (('演示文件夹','从这里看路径','换一份素材'),('双击 logs','地址栏多一层','怎么认')),
 (('只看到 latest','打开「查看」','遇到分支'),('文件扩展名','把这个选项勾上','怎么做'),('多出 .log','文件内容没变','看结果')),
 (('修改日期','和出错时刻比','看哪一列'),('时间不对','再查游戏实例','对不上')),
 (('向上一级','点向上箭头','在哪里'),('回到原文件夹','仍能看见 logs','看结果'),('完整路径','点地址栏空白处','怎么找'),('反馈时','给日志副本','最后检查'))
)
NEXT=[
 ('这一步的结果','认准刚才那份游戏','不要点启动游戏'),
 ('从哪里开始','左下方的按钮','不用启动游戏'),
 ('文件名分两种','只看到 latest','显示扩展名'),
 ('已经有 .log','可以跳过这一步','直接核对时间'),
 ('如果时间一致','记住这份文件','先别重新启动'),
 ('求助时注意','只发脱敏的副本','保留原来的文件')]
def lines(text,width,size):
    # Prefer a two-line semantic break, preserve English words.
    if measure(text,size,'Medium')<=width:return [text]
    pairs=[]
    for i in range(1,len(text)):
        l,r=text[:i].rstrip(),text[i:].lstrip()
        if not l or not r or r[0] in '，。？！、」）' or l[-1] in '「（':continue
        if l[-1].isascii() and r[0].isascii() and text[i-1]!=' ':continue
        a=measure(l,size,'Medium');b=measure(r,size,'Medium')
        pairs.append((max(a,b)*.3+abs(a-b)*.25+max(0,max(a,b)-width)*4-(80 if l[-1] in '，。' else 0),[l,r]))
    return min(pairs)[1] if pairs else [text]
def closed(c,pt,t,t0,t1,col):
    op=min(ss(t,t0,.18),1-ss(t,t1-.15,.15))
    if op<.001:return
    x,y,w,h=pt
    u,l,L,D=VIEW
    left=max(u+9,x-10);top=max(l+9,y-8)
    w=min(x+w+10,u+L-9)-left;h=min(y+h+8,l+D-9)-top
    if min(w,h)<15:return
    r=sk.RRect.MakeRectXY(R(left,top,w,h),12,12)
    c.save();c.clipRRect(r,sk.ClipOp.kDifference,True)
    c.drawColor(alpha(DEEP,.105*op),sk.BlendMode.kSrcOver)
    c.restore()
    for lw,tint in [(15,alpha(DEEP,.33)),(12,white),(7,col)]:
        c.drawRRect(r,sk.Paint(Style=sk.Paint.kStroke_Style,StrokeWidth=lw,AntiAlias=True,Color=alpha(tint,op)))
def subtitle_card(c,t,msg):
    k=soft(t,0,.34)
    width=min(1770,max(740,measure(msg,44,'Medium')+157))
    x=(1920-width)/2;y=919+(1-k)*14
    mat.card(c,x,y,width,115,26,white,1,1)
    box(c,x+37,y+27,8,61,4,SEA)
    centered(c,msg,980,y+55,44,DEEP,'Medium',width-140,.65+.35*k)
def small(c,msg,x,y,w=401,size=36,tone=OCEAN,op=1):
    a=lines(msg,w,size)
    for i,p in enumerate(a):centered(c,p,x,y+size*1.3*(i-(len(a)-1)/2),size,tone,'Medium',w,op)
def panel(c,j,m,age,t,frac,note):
    mid=1616;col=BAY if j==3 else SEA
    title,verb,tag=CUE[j][m]
    q=soft(age,0,.36)
    k=soft(t,0,.55)
    y=137+(1-k)*13
    mat.card(c,1368,y,497,422,31,white,1,1.05)
    box(c,1512,y+32,208,55,22,mat.pair(col,white,.9))
    centered(c,tag,mid,y+59,30,col,'Bold',196,.7+.3*q)
    centered(c,title,mid,y+152+13*(1-q),54,DEEP,'Bold',445,.58+.42*q)
    centered(c,verb,mid,y+230+9*(1-q),41,col,'Bold',431,.58+.42*q)
    line(c,(1407,y+286),(1826,y+286),alpha(FOG,.68),2)
    small(c,note,mid,y+350,428,34,OCEAN,.68+.32*q)
    h=soft(t,.06,.58)
    y=590+(1-h)*23
    mat.card(c,1368,y,497,284,30,white,1,1)
    a,b,d=NEXT[j]
    if j==0 and m>=2:a,b,d='怎么分清','安装时的实例名','不一定是当前版本'
    if j==1 and m>=3:a,b,d='从这里打开','文件夹里的 logs','记录了运行过程'
    if j==2 and m==1:a,b,d='另一条路线','已经有 latest.log','直接核对时间'
    if j==4 and m:a,b,d='检查两件事','选对了实例吗','之后又启动过吗'
    centered(c,a,mid,y+53,31,col,'Bold',420)
    centered(c,b,mid,y+119,43,DEEP,'Bold',445)
    centered(c,d,mid,y+183,35,OCEAN,'Medium',428)
    progress(c,1413,y+239,407,frac,col,1,9)
class Cards(Walk):
    def __init__(self):
        super().__init__()
        self.route.panels={s.key:VIEW for s in STEPS}
        self.route.frames['choose']=cut(self.rolls.read('rchoose',3.25),504,517,461,259)
        self.route.frames['place']=cut(self.rolls.read('rplayer',27.93),688,554,245,138)
        self.posters.clear()
        b,s,c=surface()
        for j,(key,d,_,_) in enumerate(TRACK):
            for end,ts in ((False,0.),(True,d-1/60)):
                self.picture(c,j,ts)
                self.posters[j,end]=native(b,True)
    def picture(self,c,j,t,captions=True):
        key,d,label,cues=TRACK[j]
        name,a=raw(key,t)
        # Preserve the button while the camera closes in, before the demo user scrolls.
        im=self.rolls.read(name,min(a,28.80) if key=='place' else a)
        cue=findcue(cues,t);beg,msg,note=cue;idx=cues.index(cue)
        mat.bed(c,3,t+2.)
        x,y,w,h=VIEW
        mat.card(c,x-9,y-9,w+18,h+18,28,white,1,1.12)
        c.save();rc(c,x,y,w,h,20)
        remap=lens(c,im,camera(name,a),VIEW)
        for u,v,target in HINTS[name]:
            if u<=a<=v:closed(c,remap(*target),a,u,v,BAY if j==3 else SEA)
        c.restore()
        mat.card(c,54,22,1811,89,24,white,1,.93)
        tx(c,'13',86,82,43,BAY,'Bold')
        line(c,(163,44),(163,91),0xffb9d8e1,3)
        tx(c,'电脑篇',194,81,39,OCEAN,'Medium')
        tx(c,'从启动器找到游戏日志',351,81,43,DEEP,'Bold',571)
        tx(c,label,1821,82,40,SEA,'Bold','r',795)
        panel(c,j,idx,t-beg,t,t/d,note)
        subtitle_card(c,t-beg,msg)
def export_cards():
    import log_walk
    log_walk.Walk=Cards
    log_walk.export(Path(os.environ['RET'])/'walk-cards-b',Path(os.environ['DEL']).parent/'入门指南-路线卡片版'/'分镜样片',Path(os.environ['MAP']))
if __name__=='__main__':export_cards()
