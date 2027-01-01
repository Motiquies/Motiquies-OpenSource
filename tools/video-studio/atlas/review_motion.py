"""Animated explanations. Never draw these as UI of a launcher or Windows."""
from pen import *
import folio as mat
from trail_map import icon
from choreography import arrive,glide
from cinema import where

DEEP=mat.deep
TEXT=mat.slate
JADE=0xff007575
PLUM=0xff654798
OCEAN=0xff185597
WARM=0xffa74719
SNOW=0xfff5f9fd
MINT=0xffe0f4ef

def blend(t,start,dur):
    return glide((t-start)/max(.01,dur))

def write(c,s,x,y,size,cl=DEEP,weight='Medium',mx=None,op=1,align='l'):
    tx(c,s,x,y,size,cl,weight,align,mx,op)

def label(c,s,cx,cy,width,cl=JADE,p=1,size=31,bg=None):
    box(c,cx-width/2,cy-31,width,62,31,alpha(bg or mat.pair(cl,white,.905),p))
    write(c,s,cx,cy+11,size,cl,'Bold',width-26,p,'c')

def paper(c,x,y,w,h,p=1,color=white,r=31):
    mat.card(c,x,y,w,h,r,color,p,.80)

def layer(c,x,y,q=1,dy=38,size=.992):
    c.save()
    c.translate(x,y+dy*(1-q))
    z=mix(size,1,q)
    c.scale(z,z)
def end(c):
    c.restore()

def legend(c,subject,detail,p,tone=JADE):
    layer(c,960,773,p,22)
    paper(c,-836,-45,1672,90,p,white,24)
    box(c,-811,-27,277,54,17,alpha(mat.pair(tone,white,.905),p))
    write(c,subject,-672,10,31,tone,'Bold',235,p,'c')
    write(c,detail,-493,13,36,DEEP,'Medium',1256,p)
    end(c)

def progress(c,x,y,w,q,tone=JADE,p=1,height=19):
    box(c,x,y,w,height,height/2,alpha(mat.pair(tone,white,.84),p))
    if q>0:
        h=height
        box(c,x,y,max(h,w*sat(q)),h,h/2,alpha(tone,p))

def arch(c,x1,y1,x2,y2,q,tone=JADE,high=0,size=12):
    """Object and stroke share the same cubic path length."""
    if q<.002:return
    dx=x2-x1
    p=path([(x1,y1),(x1+dx*.42,y1-high,x2-dx*.42,y2-high,x2,y2)])
    stroke(c,p,mat.pair(tone,white,.42),6,q)
    m=sk.PathMeasure(p,False)
    pt,_=m.getPosTan(m.getLength()*sat(q))
    dot(c,pt.x(),pt.y(),size+8,mat.pair(tone,white,.75))
    dot(c,pt.x(),pt.y(),size,tone)

def slide_title(c,i,t,tag):
    mat.bed(c,i.ch,t)
    mat.head(c,i,i.heading,'','',tag,t)
def active(j,k,a):
    return 1 if j>k else arrive(a,.01,.62) if j==k else 0

def clue(c,cx,cy,ico,name,note,q,tone,highlight=1,w=480):
    if q<.003:return
    layer(c,cx,cy,q,31)
    paper(c,-w/2,-162,w,324,q)
    shade=mat.pair(tone,white,.91-.05*highlight)
    dot(c,0,-70,57+7*highlight,alpha(shade,q))
    icon(c,ico,0,-70,tone,q,1.32+.14*highlight)
    write(c,name,0,58,44,DEEP,'Bold',w-46,q,'c')
    write(c,note,0,122,32,tone,'Medium',w-36,q,'c')
    end(c)

def diagram(pl,c,fr):
    i=pl.i
    tag=i.motion
    j,a,d=where(i,fr)
    t=fr/60
    slide_title(c,i,t,'原理示意')
    if tag in ('apply','reopen'):
        handover(c,j,a,d,t,tag)
    elif tag in ('safety','done'):
        retain(c,j,a,d,t,tag)
    elif tag in ('identity','who'):
        named(c,j,a,d,t,tag)
    else: directions(c,j,a,d,t,tag)

def named(c,j,a,d,t,tag):
    first=tag=='identity'
    h=arrive(t,.05,.65)
    layer(c,475,417,h)
    paper(c,-362,-222,724,465,h)
    label(c,'启动器里选哪一份' if first else '第一步 · 启动器',0,-146,352,JADE,h)
    icon(c,'folder' if first else 'desktop',0,-31,JADE,h,2.1)
    write(c,'Motiquies' if first else '打开原游戏',0,94,66,DEEP,'Bold',560,h,'c')
    write(c,'实例名称可以一直不变' if first else '平时用的入口',0,179,34,TEXT,'Medium',608,h,'c')
    end(c)
    st=arrive(t,.65,.64)
    layer(c,1445,417,st)
    paper(c,-362,-222,724,465,st)
    label(c,'游戏里看实际版本' if first else '第二步 · 更新器',0,-146,352,OCEAN,st)
    icon(c,'play' if first else 'update',0,-31,OCEAN,st,2)
    change=blend(a,.35,min(3,d*.46)) if j==1 else int(j>1)
    # A genuine paper roll replaces one label at a time. Never superimpose digits.
    c.save()
    c.clipRect(sk.Rect.MakeXYWH(-293,34,586,91))
    before,after=('当前版本','对照官网版本') if first else ('检查更新','自动更新已开启')
    for s,step in [(before,0),(after,1)]:write(c,s,0,102+100*(step-change),60,OCEAN,'Bold',590,st,'c')
    c.restore()
    write(c,'主菜单左下角核对' if first else '入口在游戏的「选项」里',0,179,34,TEXT,'Medium',612,st,'c')
    end(c)
    arch(c,855,416,1066,416,blend(t,.56,1.2),JADE,53)
    if not first:
        for n in range(3):
            x=blend(t,2+n*.35,2.15)
            if 0<x<1:dot(c,855+211*x,416-39.75*4*x*(1-x),11,alpha(OCEAN,math.sin(pi*x)))
    write(c,'启动' if first else '交给游戏',960,469,33,JADE,'Bold',175,st,'c')
    if first:
        hints=[('打开原实例','用你平时玩的那个入口，不用再装一份。'),('核对两个地方','对照官网，看游戏里 Motiquies 后面的数字。'),('相同且无待办','可以进服。另装了新版，去 10B 导入旧资料。')]
    else:
        hints=[('谁在工作','启动器打开游戏，整合包里的更新器检查新版本。'),('没有提示时','确认开关开启，正常退出，再从刚才的入口打开。')]
    legend(c,*hints[j],arrive(a,.06,.55))

def handover(c,j,a,d,t,tag):
    restart=tag=='reopen'
    base=arrive(t,0,.53)
    tone=OCEAN if restart else JADE
    paper(c,116,188,1688,477,base)
    left,right=264,1656
    vals=(('原来的实例','过渡版','目标版本') if restart else ('已下载','校验完成','生效'))
    xs=(left+55,960,right-55)
    if restart:
        pos=blend(a,.3,min(d*.6,3))*.5 if j==0 else (.5+.5*blend(a,.84,d*.55)) if j==1 else 1
    else:
        pos=blend(a,.65,d*.63)*.5 if j==0 else .5+.5*blend(a,1.2,d*.62)
    intro=arrive(t,.15,.63)
    line(c,(xs[0],403),(xs[2],403),alpha(mat.pair(tone,white,.83),intro),16)
    line(c,(xs[0],403),(xs[2],403),tone,16,pos)
    for idx,(x,name) in enumerate(zip(xs,vals)):
        u=arrive(t,.14+.08*idx,.5)
        selected=blend(pos,idx*.5-.04,.04) if idx else 1
        dot(c,x,403,29,alpha(white,u),alpha(mat.pair(tone,white,.69-.66*selected),u),9)
        checkmark(c,x,402,15,selected*u,tone,5)
        write(c,name,x,499,44,DEEP,'Bold',370,u,'c')
        s=(('仍用同一项','先准备更新器','回主菜单核对') if restart else ('文件已收到','等提示正常退出','重新打开原游戏'))[idx]
        write(c,s,x,556,31,TEXT,'Medium',366,u,'c')
    x=mix(xs[0],xs[2],pos)
    msg=('开始检查' if pos<.15 else '过渡中' if pos<.51 else '重新启动' if pos<.999 else '核对版本') if restart else ('正在下载' if pos<.32 else '100% · 待安装' if pos<=.5 else '正在切换' if pos<.999 else '安装完成')
    label(c,msg,x,293,286,tone,arrive(t,.13,.5),33)
    line(c,(x,335),(x,357),tone,5,arrive(t,.18,.49))
    if restart:
        hints=[('过程举例','有的旧实例需要过渡。目标版本是这次要到达的地方。'),('重启 1 次','正常退出游戏 → 等它关闭 → 打开同一个实例'),('没有次数提示','核对主菜单版本。连续不变或出现失败提示，转 10A。')]
    else:
        hints=[('先别关游戏','下载到 100% 后还有校验和安装。'),('看退出提示','等游戏进程结束，再用原实例启动。')]
    legend(c,*hints[j],arrive(a,.02,.54),tone)

def retain(c,j,a,d,t,tag):
    keep=tag=='safety'
    tone=JADE if not keep else WARM
    for k,(y,title,subtitle,ico,cl) in enumerate(((298,'整合包文件','更新器只处理本轮要改的项目','update',OCEAN),(548,'个人资料','按键、路标、收藏仍在原实例','folder',JADE))):
        op=arrive(t,.06+k*.12,.64)
        layer(c,960,y,op,34)
        paper(c,-841,-104,1682,213,op,white)
        icon(c,ico,-747,0,cl,op,1.6)
        write(c,title,-645,-8,44,DEEP,'Bold',520,op)
        write(c,subtitle,-645,51,32,TEXT,'Medium',590,op)
        if k==0:
            phase=blend(t,.61,2.15)
            roll=blend(t,3.18,1.45) if keep else 0
            width=658
            x=104
            if keep:
                progress(c,x,20,width,.64*phase*(1-roll),tone,op)
                s='正在更新' if phase<.95 else '中断 · 等待处理' if roll<.95 else '保留可用版本'
            else:
                progress(c,x,20,width,phase,cl,op)
                s='回到原来的入口' if phase<.95 else '主菜单核对版本'
            write(c,s,x,-18,37,tone if keep else cl,'Bold',680,op)
        else:
            for n,name in enumerate(('按键','地图','收藏')):
                u=arrive(t,.35+n*.16,.52)
                label(c,name,202+232*n,1,196,JADE,u,34)
        end(c)
    if keep:hints=[('普通更新失败','个人设置仍在原实例里。不要删除游戏目录。'),('按情况选','失败或回退 → 10A　已经换了实例 → 10B')]
    else:hints=[('进服再确认','用原账号进服，检查按键、地图、收藏。'),('确认能继续玩','有重复下载才看 10C，现用的游戏目录留在原处。')]
    legend(c,*hints[j],arrive(a,.06,.55),tone)

def directions(c,j,a,d,t,tag):
    names={
        'failed': [('desktop','先看主菜单','版本一致就继续','启动器可以不改名'),('update','再看开关','游戏内的「选项」','打开自动更新后，正常退出再开原游戏。'),('warning','保存报错','时间、版本和提示','整合包下载问题看 12，补装失败看 12A。')],
        'fallback':[('folder','原实例先保留','回退会保护旧文件','别删更新目录。记下提示和发生时间。'),('update','解决原因再试','仅在失败后显示','检查剩余空间、网络和文件拦截。'),('chat','继续失败','去第 13 集反馈','另装新版后再用 10B 导入资料。')],
        'report':[('folder','当前实例的游戏目录','.motiquies-update','留意最前面的点。手机里可能要打开「显示隐藏文件」。'),('chat','去第 13 集','日志与反馈','说明时间、版本和失败提示。分享前先遮住私人信息。')]
    }[tag]
    cnt=len(names)
    xs=(371,960,1549) if cnt==3 else (500,1420)
    w=486 if cnt==3 else 696
    for k,(x,(ico,title,note,_)) in enumerate(zip(xs,names)):
        tone=(OCEAN,JADE,WARM)[k] if cnt==3 else (JADE,OCEAN)[k]
        q=arrive(t,.08+.11*k,.72)
        h=active(j,k,a)
        clue(c,x,409,ico,title,note,q,tone,h,w)
        if k>0:
            arch(c,xs[k-1]+w/2+16,408,x-w/2-16,408,blend(a,.02,.7) if j==k else int(j>k),tone,28,7)
        progress(c,x-w/2+21,620,w-42,blend(a,.02,d-.12) if k==j else int(j>k),tone,q,9)
    legend(c,'当前步骤',names[j][-1],arrive(a,.06,.48))

def direct(pl,c,fr):
    i=pl.i
    if getattr(i,'retake',''):
        from review_takes import show_take
        return show_take(pl,c,fr)
    if i.motion in ('identity','apply','safety','who','done','failed','fallback','reopen','report'):
        return diagram(pl,c,fr)
    from review_lessons import scene
    return scene(pl,c,fr)
