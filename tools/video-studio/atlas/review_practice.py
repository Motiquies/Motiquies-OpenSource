"""Causal illustrations and a review quiz, kept separate from the desktop footage."""
from review_motion import *
from review_tools import icons

def browser(pl,c,fr):
    i=pl.i
    j,a,d=where(i,fr)
    compact=(i.index==28)
    slide_title(c,i,fr/60,'原理示意')
    if compact and j==3:
        # Native browser toolbar from the old recording. Do not invent an export dialog.
        q=arrive(a,0,.52)
        paper(c,177,176,1566,216,q,white)
        ribbon=pl.vid('../../take-reel/rmxbookmark.mp4')
        im=ribbon((4.2+.52*a)*ribbon.fps)
        pic(c,im,201,199,1518,1518*103/1024,q,src=(0,0,1024,103))
        x=226
        if a>.6:
            box(c,x-22,299,116,51,9,None,alpha(JADE,arrive(a,.6,.42)),5)
        label(c,'原浏览器 · 左上角找「收藏」',540,453,676,JADE,q,37)
        arch(c,878,451,1070,451,blend(a,.4,1.25),JADE,21)
        label(c,'管理收藏夹',1342,453,539,OCEAN,arrive(a,1.13,.5),37)
        p=arrive(a,2.3,.75)
        layer(c,960,611,p,19)
        paper(c,-770,-69,1540,138,p)
        if p>.02:
            icon(c,'folder',-648,0,OCEAN,p,1.31)
            write(c,'导出书签',-534,16,46,DEEP,'Bold',370,p)
            arch(c,-242,2,57,2,blend(a,2.6,.98),OCEAN,29)
            write(c,'收藏夹.html',138,15,48,OCEAN,'Bold',537,p)
        end(c)
        legend(c,'先留资料','只演示位置和文件去向，具体菜单随浏览器版本变化。',arrive(a,.18,.6),JADE)
        return
    group={
       (28,4):('收藏夹.html','点开常用网址','另查登录方式','书签文件不含账号密码','试一试','能打开网址，不保证记住了登录信息。','folder','web'),
       (34,2):('原来的文件','保留导出的 HTML','导入收藏夹','选文件，再确认网址都在','成功标志','在新浏览器的收藏夹里，点开熟悉的页面。','folder','web'),
       (34,3):('点外部链接','系统的默认浏览器','自己打开浏览器','浏览器的启动页','先分清','入口不同，查的位置也不同。不要为了换主页反复改默认应用。','desktop','web'),
       (34,4):('网页自己跳转','检查不需要的扩展','关掉又出现','查同名程序和来源','只改确认过的','如果不认识扩展，先记下名字和来源，别随意改安全设置。','web','warning'),
       (34,5):('写着网址','查浏览器的网站通知','写着软件名','查程序的设置和来源','仍然分不清','先留完整界面。涉及风险提示，转 11。分享前遮个人资料。','web','desktop')
    }[i.index,j]
    left,sub1,right,sub2,lab,detail,ia,ib=group
    relay=j==2
    for n,(ico,txt,note,cl) in enumerate(((ia,left,sub1,JADE),(ib,right,sub2,OCEAN))):
        p=arrive(a,.03+(1.43 if relay else .45)*n,.6)
        clue(c,(505,1415)[n],433,ico,txt,note,p,cl,1,704)
    if relay:
        arch(c,878,436,1040,436,blend(a,.61,1.34),JADE,52)
    else:
        phase=blend(a,0,.94)
        line(c,(960,300),(960,300+247*phase),alpha(OCEAN,.44*phase),4)
    legend(c,lab,detail,arrive(a,1.08,.63),OCEAN)
