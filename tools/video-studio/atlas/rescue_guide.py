"""Repair routes for the download, launcher and server help films.

Local source pixels only. A frame may be held while the lens moves, but no
control, pointer, receipt or error is painted into an application. Source frame
and reticle use the very same transform. Titles, conditional routes, the
animated filename and checksum guides live outside the source rectangle.
"""
from functools import wraps
from dataclasses import dataclass
from pen import (R, alpha, box, centered, curve, dot, line, loadpic, measure,
                 mix, pic, sat, sk, tx, white)
import cinema
from choreography import arrive, glide, words
import folio as mat
from care import Notice
from follow_real import lens, arrival
from log_cards import VIEW, closed

_SLATE=0xFF214758
_MINT=0xFF00736A
_BLUE=0xFF165981
_WARM=0xFFAA421F
_PATH='../../current/routes.png'
_TITLE='../../current/title.png'
_HOLD=Notice('check','保留旧实例','自动更新失败看 10A，别删旧目录。',
             '另装新版后，用 10B 从旧实例导入资料。')

# Keys refer to (chapter, original shot). This prevents changes to the same
# footage in the first-install route or in the Android and security films.
_COPY={
'12':{
(3,5):('下载中断，换同一种包的线路',('中国线路与 GitHub 备用','校验文件不含游戏'),
       '先试中国线路。网络正常仍下载失败，就在同一张卡上换「GitHub 备用」。',
       '「下载校验文件」只下载核对信息。要安装游戏，请点前面两条线路中的一条。'),
(3,6):('找到浏览器刚才保存的文件',('按 Ctrl 和 J','点文件夹图标'),
       '在 Edge 或 Chrome 里，按住 Ctrl 再按 J，打开下载记录。先确认这次已经下完。',
       '找到 Motiquies 那一行，点文件夹图标。浏览器会带你到实际保存的位置。'),
(3,7):('也可以自己打开下载目录',('Win 和 E','找不到就回浏览器'),
       '按住 Windows 徽标键再按 E，打开文件资源管理器。点左侧「下载」。',
       '找不到同名文件，可能保存到了别处。回浏览器按 Ctrl 和 J，点那一项的文件夹图标。'),
(3,9):('同样是 ZIP，打开方式不同',('看文件名的结尾','没下完先等'),
       'portable.zip 是便携包，要解压。CurseForge.zip 是标准包，整个交给启动器导入。',
       '如果最后还有 .crdownload 或 .part，先看下载进度。不要自己把后缀改成 .zip。'),
(12,1):('只下到一个小文件',('找真正的 ZIP','被拦截看 11'),
        '小文件以 .sha256 结尾，只有核对信息。回到同一种包的卡片，点下载线路，再看浏览器记录。',None),
(12,2):('损坏还是选错了包',('核对方法看 11A','导入选标准包'),
        '提示压缩包损坏或意外结束，先看磁盘空间。核对同一版本、同一种包的校验值，做法见 11A。',
        '提示导入格式不支持，检查选的是不是 CurseForge.zip。便携包、解压出的文件夹和单个 JAR 都不能当作标准包。'),
(3,21):('这次用 Windows 打开便携包',('从右击后的菜单开始','选文件资源管理器'),
        '如果弹出推广，先关掉它。右击便携包，点「打开方式」。',
        '选「文件资源管理器」。只用这一次，不必勾「始终使用」，点「确定」。'),
(3,22):('用文件资源管理器解压',('再右击便携包','反复被接管看 01A'),
        '回到下载目录。再右击原来的便携包，点「全部解压缩」。',
        '提取到新文件夹。等完成后继续看 02。总弹广告或默认程序反复被改，去 01A 卸载不需要的工具。')
},
'12A':{
(12,3):('先找下载任务里停住的那一行',('蓝色对勾表示完成','失败看详细信息'),
        '看任务列表。打勾的已经完成，百分比还在变就继续等。安装游戏还要分别下载模组和 NeoForge。',None),
(12,4):('PCL2 先看错误原文',('版本列表和模组是两项','重开原启动脚本'),
        '仅在报错写着「无对应的 json 下载地址」时，才到 PCL2 设置里的「其他、下载」，检查版本列表源。',None),
(12,6):('手机里哪个下载源管模组',('主页右上角的齿轮','看下面的「资源平台下载源」'),
        '从 Zalith 主页点最右上角的齿轮。在设置里选左侧「启动器设置」。',
        '找「资源平台下载源」。它上面还有一行「游戏内容下载源」，这次先不改那一行。'),
(12,7):('模组慢时再试镜像',('记住原来的选择','没改善就改回原值'),
        '展开「资源平台下载源」，先记住原值。点「尽量使用镜像源」，回到刚才失败的任务重试一次。',
        '如果更慢或没有改善，改回原来的选项。这台手机原来选的是「自动」。'),
(12,8):('有了 ZIP 还要下载什么',('模组另行获取','核对文件名和版本'),None,
        '先按提示重试。仅当启动器要求手动获取时，按它标出的文件名和版本，从作者的发布页取原文件。'),
(12,9):('先确认要补到哪一份游戏',('打开当前实例','只在缺少时补原件'),
        '先看启动器指定的位置。已装好却缺少模组，才打开这份游戏自己的 mods 文件夹。',None),
(4,9):('例如模组只下载了一半',('保存最早的完整错误','退出 PCL2 后再启动'),
       '比如看到「获取 Mod 下载信息失败」，先截下完整提示，记下时间。接着往下找具体原因。',None),
(4,10):('又要起名，先别重复安装',('核对旧实例','重新启动脚本','更新看 10A，迁移看 10B'),
        '如果反复要求给实例起名，先取消。在「版本选择」里等列表加载完，看看原来的游戏还在不在。',
        '退出启动器，再运行原来的启动脚本。新版脚本可能把未装好的实例移到 patch 下的 recovery，先保留。',
        _HOLD.subtitle),
(4,18):('内存先让启动器自动分配',('优先使用自动配置','只处理出问题的实例'),
        '图中是 PCL2 全局设置。优先保留「自动配置」。数字随电脑情况变化，不必照抄这台电脑的数值。',
        '自动分配确实有问题，才去这份游戏的「版本设置」里调内存。先记原值，只改这一份。'),
(5,5):('HMCL 连主页都打不开',('只在报错写明 JavaFX 时检查','保留下载好的 ZIP'),
       '画面是正常打开的 HMCL。如果连这里都进不来，且提示缺少 JavaFX，先检查网络，再重开启动器。',
       '仍提示缺少 JavaFX，按 HMCL 官方说明选择带 JavaFX 的运行环境。不必重下整合包。'),
(5,19):('只在启动器明确要求时手动补',('先看指定文件名','再看指定位置'),
        '先看卡住的是哪个文件。只有启动器明确要求手动下载，才按提示打开作者的发布页。',None),
(5,20):('从英文主菜单找到语言选项',('Options 左边的小地球',),None),
(5,21):('切回简体中文',('简体中文（中国大陆）','右下角 Done'),None,None)
},
'12C':{
(7,7):('什么时候用「直接输入地址」',('自己填地址才用它','平时选线路，再加入'),
        '只有管理员另给了服务器地址，才点「直接输入地址」。平时用上面的线路列表。',
        '先点中列表里的一行，再点左边「加入服务器」。没选中时，按钮会是灰色。'),
(7,8):('误入地址页怎样返回',('先看「服务器地址」','点「取消」回列表'),
        '看到「服务器地址」这一格，就到了手动输入页。只填管理员给的服务器地址。',
        '如果只是误点，点「取消」回到线路列表。这里不用填官网网址、群号或验证码。'),
(7,9):('超时先试另一条线路',('全失败再查维护公告','出现绑定提示看 07'),
        '提示超时，先回列表换一条线路。都不通，再检查能不能上网、是否有维护公告。',
        '如果已出现绑定指令，说明线路已经连通。第一次来本服，转到 07。验证码以自己的屏幕为准。'),
(8,15):('正版验证暂时失败',('设过本服密码才能离线兜底','无密码仍需正版验证'),
        '设过本服密码的正版玩家，可尝试用原玩家名离线登录，按提示输入 /login 和本服密码。离线账号进服也要联网。',None),
(8,17):('绑定过却再次提示绑定',('对照机器人确认的玩家名','隐私处理看 13'),
        '先核对启动器选中的玩家名，和机器人确认的名字保持一致。不要反复换名字注册。',None),
(12,19):('按断线原文选择下一步',('超时、绑定和登录分开查','版本和报错记录看 13'),
         '超时先换线路。看到 /mc bind，按 07 绑定。登录失败先核对玩家名和本服密码，不要重复注册。',None)
}}


def install():
    import trail_plan,care
    if getattr(trail_plan,'_rescue_captions',False):return
    before=trail_plan.revise_item
    care.directory()[1].setdefault(_HOLD.subtitle,_HOLD)
    @wraps(before)
    def revised(it):
        it=before(it)
        edit=_COPY.get(getattr(it,'episode',''),{}).get((it.ch,it.index))
        if edit:
            heading,keys,*lines=edit
            if len(lines)!=len(it.sub) or len(lines)!=len(keys):
                raise ValueError((it.episode,it.ch,it.index,'cue length changed'))
            it.heading=it.title=heading
            it.keys=list(keys)
            it.sub=[line if line is not None else old for old,line in zip(it.sub,lines)]
        return it
    trail_plan.revise_item=revised
    trail_plan._rescue_captions=True


def _raw(pl,name,seconds=None):
    if seconds is None:return loadpic(name)
    v=pl.vid('reels/'+name+'.mp4')
    return v(round(seconds*v.fps))


def _clock(t,*pairs):
    """Linear tape within each section, including holds. Never reverse a click."""
    if t<=pairs[0][0]:return pairs[0][1]
    left,s=pairs[0]
    for right,e in pairs[1:]:
        if t<=right:return mix(s,e,sat((t-left)/(right-left)))
        left,s=right,e
    return s


def _shot(c,img,pose,age,marks=(),area=None):
    """A legal source crop and a closed outline in source coordinates."""
    x,y,w,h=VIEW
    mat.card(c,x-4,y-4,w+8,h+8,27,white,1,1.08)
    c.save()
    try:
        c.clipRRect(sk.RRect.MakeRectXY(R(*VIEW),24,24),True)
        project=lens(c,img,pose,VIEW,area)
        for mark in marks:
            t0,t1,rect,*hue=mark
            if not t0<age<t1:continue
            pos=project(*rect)
            if not cinema.inside(pos,VIEW,m=1):continue
            closed(c,pos,age,t0,t1,hue[0] if hue else _MINT)
    finally:c.restore()


def _rail(c,t,cue,lead,verb,note,trail,focus,color=_MINT):
    """A linked mini-route stays outside the source. Its focus follows the shot."""
    x,w=1371,485
    y=146+(1-arrive(t,0,.45))*13
    mat.card(c,x,y,w,315,26,white,1,1.1)
    a=arrive(cue,0,.35)
    centered(c,lead,x+w/2,y+60,32,color,'Bold',430,a)
    centered(c,verb,x+w/2,y+145+11*(1-a),49,mat.deep,'Bold',431,a)
    line(c,(x+43,y+199),(x+w-43,y+199),0xFFE3EEEE,2,glide(cue/.52))
    centered(c,note,x+w/2,y+254+9*(1-a),33,mat.slate,'Medium',433,a)
    yy=490+14*(1-arrive(t,.09,.4))
    mat.card(c,x,yy,w,376,26,white,1,1.06)
    pts=[yy+77+j*110 for j in range(3)]
    line(c,(x+59,pts[0]),(x+59,pts[-1]),0xFFD3E2E6,4,glide(t/.75))
    pos=pts[0]+110*focus
    line(c,(x+59,pts[0]),(x+59,pos),color,4,glide(t/.75))
    for j,label in enumerate(trail):
        k=arrive(t,.08+j*.10,.48)
        g=glide(1-abs(focus-j))
        dot(c,x+59,pts[j],11,alpha(mat.pair(0xFFAAC6CD,color,g),k),white,2)
        tx(c,label,x+96+6*g,pts[j]+12+9*(1-k),35,
           mat.pair(mat.slate,color,g),'Bold' if g>.7 else 'Medium','l',350,k)
    dot(c,x+59,pos,17,None,alpha(color,.85*arrive(t,.1,.5)),2.6)


def _stage(pl,c,fr,label):
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    mat.bed(c,i.ch,t)
    mat.head(c,i,i.heading,i.keys[j],i.role,label,t,0,fr/i.frames)
    return t,j,age,span


def _g(t,at,length=.54):
    return glide((t-at)/length)


def _idx(t,first,second):
    return _g(t,first)+_g(t,second)


def _zoom(c,img,age,span,target,cam,col=_MINT,initial=None):
    w,h=img.width(),img.height()
    initial=initial or (w/2,h/2,w)
    q=_g(age,.14,1.48)
    pose=tuple(mix(a,b,q) for a,b in zip(initial,cam))
    _shot(c,img,pose,age,((.85,span,target,col),))



def _site(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'官网实录')
    s=_clock(t,(0,.57),(5,2.09),(10,2.79),(12,3.27))
    im=_raw(pl,'rdownload',s)
    view=arrival([(0,960,540,1920),(1.62,588,543,725),(2.67,588,543,725),
                  (3.72,529,547,539),(4.88,529,547,539),
                  (6.27,594,590,594),(8.72,594,590,594),(10.34,536,552,558)],t)
    _shot(c,im,view,t,((.84,2.69,(360,557,88,39)),(2.86,4.95,(470,557,105,39),_BLUE),
                      (5.24,8.85,(595,557,111,39),_WARM),
                      (9.19,11.91,(358,557,221,39))))
    if t<2.74: label=('同一张卡','中国线路','先检查网络是否正常')
    elif t<5:label=('换个来源','GitHub 备用','包的种类不要换')
    elif t<9.03:label=('核对用的小文件','下载校验文件','文件名最后是 .sha256')
    else:label=('要安装游戏','选前两项之一','看准便携版或标准包')
    _rail(c,t,t-max(x for x in (0,2.74,5,9.03) if x<=t),*label,
          ('中国线路','GitHub 备用','校验值看 11A'),
          _idx(t,2.46,4.79)-2*_g(t,8.78),_WARM if 5<=t<9.03 else _MINT)


def _downloads(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'浏览器实录')
    s=_clock(t,(0,1.2),(1.48,2.35),(5.48,6.1),(8.2,9.4),(9.7,11.63),(11.73,14.43))
    im=_raw(pl,'rfolderpick',s)
    view=arrival([(0,960,540,1920),(1,960,540,1920),(2.67,1660,171,683),
                  (5.33,1660,171,683),(6.43,1676,153,489),(7.86,1676,153,489),
                  (8.96,960,540,1920),(10.65,350,182,691)],t)
    _shot(c,im,view,t,((1.84,5.26,(1467,108,347,48)),(5.71,8.15,(1713,110,40,37)),
                       (10.16,11.72,(176,145,235,23))))
    if t<5.41:label=('Ctrl + J','找到下载记录','看看是下载中还是完成')
    elif t<9.6:label=('文件夹图标','在文件夹中显示','不要点旁边的垃圾桶')
    else:label=('浏览器已定位','看选中的文件','实际位置由下载设置决定')
    _rail(c,t,t-max(x for x in (0,5.41,9.6) if x<=t),*label,
          ('下载记录','在文件夹中显示','看到保存位置'),_idx(t,5.21,9.4))


def _names(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'文件实录')
    s=_clock(t,(0,19.73),(6.08,22.98),(12.93,24.81))
    im=_raw(pl,'rext',s)
    view=arrival([(0,517,238,1022),(1.22,319,184,536),(2.89,319,184,536),
                  (4,326,218,503),(6.14,326,218,503),(7.27,301,202,401)],t)
    _shot(c,im,view,t,((.72,2.99,(175,146,226,20)),(3.29,6.22,(175,241,208,20),_BLUE),
                       (6.85,12.92,(358,241,22,19),_BLUE)))
    # Magnify the *actual* part after the last hyphen and trace its endpoint.
    # The rest of the list remains in the source so two ZIPs can be compared.
    ix=0 if t<3.09 else (1 if t<6.43 else 2)
    dt=t-(0,3.09,6.43)[ix]
    tag=('便携包','标准包','都要完整下载')[ix]
    clr=(_MINT,_BLUE,_WARM)[ix]
    tag2=('解压到新文件夹','整个 ZIP 交给启动器','看最后一个点')[ix]
    top=151+12*(1-arrive(t,.08,.45))
    mat.card(c,1371,top,485,323,26,white,1,1.04)
    words(c,centered,dt,tag,1614,top+62,35,clr,'Bold',417)
    crop=((327,147,72,19),(294,242,89,19),(294,242,89,19))[ix]
    ratio=4.08
    x=1614-crop[2]*ratio/2
    pic(c,im,x,top+126,crop[2]*ratio,crop[3]*ratio,src=crop)
    x1=x+(359-crop[0])*ratio if ix==2 else x
    line(c,(x1,top+212),(x+crop[2]*ratio,top+212),clr,4,_g(dt,.18,.85))
    words(c,centered,dt,tag2,1614,top+263,37,mat.deep,'Bold',427,wait=.18)
    mat.card(c,1371,496,485,365,26,white,1,1.05)
    if not j:
        title='结尾同为 .zip'
        note='看它前面的名称'
        hints=('portable','CurseForge')
    else:
        title='后面还有这些字？'
        note='回到下载记录看进度'
        hints=('.crdownload','.part')
    centered(c,title,1614,558,36,mat.deep,'Bold',428)
    for k,msg in enumerate(hints):
        y=632+67*k
        q=arrive(a,.18+.20*k,.54)
        color=_WARM if j else (_MINT,_BLUE)[k]
        centered(c,msg,1614,y+9*(1-q),40,color,'Bold',431,q)
    centered(c,note,1614,803,34,mat.slate,'Medium',423)


def _missing(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'下载实录')
    im=_raw(pl,'rdownload',_clock(t,(0,1.28),(3.3,4.74),(7.23,9.12),(10.4,10.5),(15.43,12.43)))
    view=arrival([(0,647,530,1140),(1.12,527,549,587),(4.97,527,549,587),
                  (6.38,960,540,1920),(7.39,960,540,1920),(8.68,1630,160,616)],t)
    _shot(c,im,view,t,((.6,2.86,(592,553,113,43),_WARM),
                       (3,5.29,(359,555,94,43)),(8.23,15.3,(1459,104,363,56))))
    if not j:
        _rail(c,t,a,'同一张下载卡','要拿到 ZIP','校验文件只有核对信息',
              ('认准文件名','点下载线路','打开下载记录'),_idx(t,2.64,5.19))
    else:
        _rail(c,t,a,'图中正常下载','按实际状态判断','遇到安全拦截先停下',
              ('还在下载就等','已完成就找文件','被拦截看 11'),_idx(a,1.64,4.11),_WARM)


def _checksum(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'同包实录')
    if not j:
        # Both strips come directly from the same 3.5.0 portable-package
        # tutorial captures. No digest is retyped or manufactured.
        for k,(raw,sec,txt) in enumerate((
            ('rdownload',1.,'官网下载页的 SHA-256'),
            ('rcheck',22.7,'从下载的文件算出的 SHA-256'))):
            im=_raw(pl,raw,sec)
            y=146+366*k
            mat.card(c,63,y,1280,352,26,white,1,1.1)
            centered(c,txt,703,y+50,35,mat.deep,'Bold',1120)
            # Give both 64-character lines the same display width. On the
            # website the file name is directly below the value. In the
            # command output the same row includes the full path on the right.
            if k==0:
                pic(c,im,108,y+89,1187,95,src=(364,689,525,42))
                pic(c,im,351,y+197,704,111,src=(373,799,267,42))
            else:
                pic(c,im,108,y+101,1187,65,src=(110,161,548,30))
                pic(c,im,108,y+206,1187,90,src=(681,157,502,38))
            x0,yy=147,y+134
            w=1108
            v=glide((a-.77)/4.94)
            if v>.001:
                line(c,(x0,yy+39),(x0+w*v,yy+39),_MINT,4)
                if v<1:line(c,(x0+w*v,yy-37),(x0+w*v,yy+39),_MINT,2)
        _rail(c,t,a,'实际对照','同一份便携包','换了版本就要重新核对',
              ('同版本、同种包','所有字符逐一比','核对操作看 11A'),_idx(a,1.2,5.54))
    else:
        im=_raw(pl,'rext',19.26+min(a,5.6))
        _zoom(c,im,a,d,(175,241,208,20),(330,217,479),_BLUE,(552,291,1090))
        _rail(c,t,a,'启动器要求导入时','选标准 ZIP','保留原来的压缩状态',
              ('找到 CurseForge.zip','不提前解压','启动器导入'),_idx(a,2.38,5.5),_BLUE)


def _unzip(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'连续实录')
    total=t+(686/60 if pl.k==(3,22) else 0)
    # A single 34.1-second shot. The edit speeds up the wait at the end.
    # It ends on the real, still-running progress bar with a cue to wait.
    s=_clock(total,(0,0),(3.19,3.12),(6.96,7.16),(7.86,8.43),
             (11.433333333,11.32),(12.71,13.22),(13.14,13.94),
             (16.20,17.46),(16.41,17.90),(18.11,19.82),
             (21.65,24.91),(22.75,26.54),(24.97,33.91))
    im=_raw(pl,'runzip',s)
    pose=arrival([(0,632,355,1263),(1.12,394,310,747),(2.72,394,310,747),
                  (3.69,476,304,563),(6.71,476,304,563),(7.71,874,448,1277),
                  (8.32,958,462,879),(9.64,958,462,879),(10.45,977,510,732),
                  (11.38,977,510,732),(12.58,436,267,829),(13.40,436,267,829),
                  (14.47,465,262,561),(15.71,465,262,561),(16.63,876,430,1450),
                  (17.38,948,479,804),(18.86,948,479,804),(19.96,1104,663,580),
                  (21.59,1104,663,580),(22.79,797,500,1404),(23.62,467,340,691)],total)
    _shot(c,im,pose,total,((.65,2.61,(176,144,137,21)),(3.11,6.87,(331,304,275,25)),
                           (7.96,9.76,(760,354,391,52)),(10.21,11.42,(925,606,203,34)),
                           (12.17,12.94,(176,144,215,21)),(13.31,16.01,(343,212,277,25)),
                           (16.94,19.03,(692,421,436,26)),(19.56,21.47,(1099,729,75,26)),
                           (23.32,24.96,(267,308,410,51))))
    if total<7.49:
        _rail(c,t,t,'Windows 10 实例','右击便携包' if t<3.05 else '打开方式',
              '示例从已展开的菜单开始' if t<3.05 else '不需要购买会员',
              ('找到原来的 ZIP','右键菜单','打开方式'),_idx(t,1.19,3.07))
    elif total<686/60:
        _rail(c,t,total-7.49,'只用这一次','文件资源管理器','图中「始终使用」未勾选',
              ('选择系统工具','不用勾始终使用','点确定'),_idx(total,8.82,10.07))
    elif total<16.51:
        _rail(c,t,total-686/60,'回到下载目录','再右击原文件','标准包导入不用解压',
              ('便携版 ZIP','全部解压缩','检查提取位置'),_idx(total,13.46,16.15))
    elif total<22.55:
        _rail(c,t,total-16.51,'提取到新文件夹','确认没有同名文件','遇到覆盖提示先取消',
              ('看目标位置','点提取','等进度完成'),_idx(total,19.11,21.59))
    else:
        _rail(c,t,total-22.55,'这里加快了等待过程','还没解压完','等完成后再打开新文件夹',
              ('等待完成','继续安装看 02','反复被改看 01A'),
              _idx(total,23.26,24.15),_BLUE)



@dataclass(frozen=True)
class _Detail:
    source:object               # still, or (reel, start, end) in seconds
    box:tuple                   # focus in raw source pixels
    camera:tuple                # centre X, centre Y, visible width
    line:tuple                  # observation • action • qualifier
    trail:tuple                 # late cues on the same path
    tone:int=_MINT
    begin:tuple=()
    mask:tuple=()


_PROGRESS='surround/tasksdownload.png'
_ERROR='surround/pclconfirm.png'
_JARS='surround/hmdownload.png'
_INSTANCE='surround/instance.png'
_RECOVERY=_Detail(('rstart',1.25,7.47),(175,181,146,21),(347,191,562),
                  ('先退出 PCL2','回到原解压目录','Start-Motiquies.cmd'),
                  ('退出启动器','重新运行脚本','等它检查完成'),_MINT,(649,333,1277))
_ISSUE=_Detail(_ERROR,(620,447,195,26),(796,481,512),
               ('例如遇到这个提示','获取 Mod 下载信息失败','向下找第一处失败原因'),
               ('保留完整提示','记下时间','不要删安装目录'),_WARM,(959,504,1030))
_WHERE=_Detail(_INSTANCE,(1034,639,143,37),(1004,622,617),
               ('PCL2 版本设置','Mod 文件夹','只检查当前这份游戏'),
               ('选中对应实例','版本设置','Mod 文件夹'),_MINT,(956,513,1016))
_HM=_Detail(_JARS,(744,508,430,109),(949,564,571),
            ('这个任务还在下载','核对具体文件','这不是手动下载提示'),
            ('下载中就等','报错要看文件名','按提示核对版本'),_BLUE,(968,522,1062))
# The first cue of some edits is a condition, not an error seen on screen.
# Keep the literal message visible and describe the branch on the other card.
_DETAIL={
('12A',(12,3)):(
    _Detail(_PROGRESS,(778,425,107,22),(939,490,465),
            ('PCL2 任务管理','对勾表示完成','如图「下载 Mod」'),
            ('看单项任务','有对勾就完成','再看百分比'),_MINT,(969,516,1135)),
    _Detail(_PROGRESS,(776,603,163,26),(896,584,463),
            ('总进度并非每项的进度','还在装 NeoForge','图中这一步是 17%'),
            ('数值变化就等','出错先留原文','不要重复导入'),_BLUE,(903,476,560))),
('12A',(12,4)):(
    _Detail(_PROGRESS,(777,426,158,48),(938,460,523),
            ('图中两项均已完成','Mod 和 json 分开看','按自己弹出的错误判断'),
            ('先看报错原文','写明 json 地址','再查版本列表源'),_BLUE,(975,514,1181)),
    _RECOVERY),
('12A',(12,6)):(
    _Detail('stills/shot-06-07.png',(1530,13,42,42),(1290,139,621),
            ('Zalith 主页','右上角的齿轮','从这里进入设置'),
            ('手机主页','齿轮','启动器设置')),
    _Detail('stills/shot-12-06.png',(160,496,223,106),(297,492,673),
            ('先看左侧菜单','资源平台下载源','上一行是游戏内容下载源'),
            ('启动器设置','向下找资源平台','点这一行展开'))),
('12A',(12,7)):(
    _Detail('stills/shot-12-07.png',(30,264,236,49),(242,254,456),
            ('这个菜单有三项','尽量使用镜像源','原值先记下来'),
            ('记下原值','改一次','回原任务重试'),_MINT,(298,170,604)),
    _Detail('stills/shot-12-07.png',(29,121,122,46),(187,119,417),
            ('没有改善','改回原值','图中原来选的是自动'),
            ('不要连续切换','回到同一个菜单','恢复原来的选择'),_BLUE,(242,254,456))),
('12A',(12,8)):(
    _Detail(_PROGRESS,(777,396,160,53),(930,447,467),
            ('整合包安装任务','另行下载模组','由启动器按清单获取'),
            ('解压整合包','获取下载信息','再下载 Mod'),_MINT,(960,513,1222)),
    _HM),
('12A',(12,9)):(
    _WHERE,
    _Detail(('rcupfolder',3.36,3.83),(175,411,63,20),(289,414,438),
            ('实例目录示例','看 mods 这一行','上面的 logs 只放日志'),
            ('先退出游戏','先查现有文件','已有同名就停下'),_WARM,(651,414,1290))),
('12A',(4,18)):(
    _Detail('surround/memory.png',(697,425,94,26),(828,465,508),
            ('PCL2 全局设置','优先自动配置','图中的内存数字仅供参考'),
            ('先保留自动','正常就不改','只有出问题才调'),_MINT,(966,547,1280)),
    _Detail('surround/vercfg.png',(710,675,131,85),(789,695,260),
            ('本实例的版本设置','默认跟随全局','只改本实例时才选自定义'),
            ('找到内存分配','记下原值','一次只改一项'),_BLUE,(788,699,427),(662,622,715,157))),
('12A',(5,5)):(
    _Detail('surround/hmclhome.png',(563,299,311,43),(814,381,678),
            ('正常打开的画面','先确认能否到主页','这里没有 JavaFX 错误'),
            ('进不了主页','看是否写 JavaFX','先联网重试'),_MINT,(963,548,1297)),
    _Detail('surround/hmclhome.png',(563,299,311,43),(946,511,998),
            ('只在提示缺少组件时','查看 HMCL 官方帮助','找带 JavaFX 的运行环境'),
            ('处理启动器','保留原来的 ZIP','不用再下整合包'),_BLUE,(814,381,678))),
('12A',(5,19)):(
    _HM,
    _Detail(_JARS,(746,557,126,57),(888,581,502),
            ('手动获取的前提','启动器明确要求','图中仍由启动器下载'),
            ('不替换不同版本','看要求放在哪','不确定先询问'),_WARM,(949,564,571))),
('12C',(7,8)):(
    _Detail('stills/shot-07-08.png',(660,348,600,60),(960,388,934),
            ('自己输入地址时','看服务器地址栏','只填管理员给的地址'),
            ('先核对地址','不是官网网址','无需输入验证码')),
    _Detail('stills/shot-07-08.png',(660,665,600,61),(960,637,965),
            ('从这里返回','点「取消」','回到预设线路'),
            ('取消','选中线路','加入服务器'),_MINT,(960,388,934))),
('12C',(8,17)):(
    _Detail(('rplayer',17.85,19.42),(546,529,263,31),(683,519,477),
            ('启动器里的示例名字','核对游戏玩家名','按机器人确认的名字登录'),
            ('查看选中的账号','逐字核对','不要新注册'),_MINT,(940,545,1322)),
    _Detail(_PATH,(79,312,651,233),(420,480,843),
            ('求助时看 13','先遮住敏感信息','不要发密码或验证码'),
            ('记下时间','线路和玩家名','发脱敏后的报错'),_WARM)),
('12C',(12,19)):(
    _Detail(_PATH,(78,312,651,232),(420,476,846),
            ('根据屏幕提示','确认卡在哪一步','登录失败不要反复注册'),
            ('超时就换线路','绑定提示看 07','登录查名字和密码')),
    _Detail(_TITLE,(2,640,125,18),(139,615,409),
            ('主菜单左下角','这里是游戏版本','启动器名字可能一直不变'),
            ('记录时间和报错','保留当次日志','反馈方法看 13'),_BLUE))
}


def _details(pl,c,fr):
    t=fr/60
    j,a,d=cinema.where(pl.i,fr)
    scene=_DETAIL[(pl.i.episode,pl.k)][j]
    src=scene.source
    if isinstance(src,str):
        im=_raw(pl,src)
        tag='实机画面'
    else:
        name,x,z=src
        im=_raw(pl,name,mix(x,z,sat(a/max(d-.9,.6))))
        tag='操作实录'
    _stage(pl,c,fr,tag)
    if not scene.mask:
        _zoom(c,im,a,d,scene.box,scene.camera,scene.tone,scene.begin or None)
    else:
        cam=arrival([(0,*scene.begin),(1.43,*scene.camera)],a)
        _shot(c,im,cam,a,((.66,d,scene.box,scene.tone),),scene.mask)
    _rail(c,t,a,*scene.line,scene.trail,_idx(a,.32*d,.67*d),scene.tone)


def _retry(pl,c,fr):
    if fr<pl.i.local[1]:
        t,j,a,d=_stage(pl,c,fr,'3.5.0 实拍')
        im=_raw(pl,_ISSUE.source)
        _zoom(c,im,a,d,_ISSUE.box,_ISSUE.camera,_ISSUE.tone,_ISSUE.begin)
        _rail(c,t,a,*_ISSUE.line,_ISSUE.trail,_idx(a,1.91,4.12),_WARM)
        return
    t,j,a,d=_stage(pl,c,fr,'便携版实录')
    # The recorded click opens a publisher warning. Stop before any decision.
    src=_clock(a,(0,4.76),(2.39,7.4),(3.35,8.7),(5.75,11.15))
    im=_raw(pl,'rstart',src)
    pose=arrival([(0,340,208,669),(1.89,305,201,503),
                  (3.08,762,419,1570),(4.05,961,516,957)],a)
    _shot(c,im,pose,a,((.22,2.27,(175,181,146,21)),
                        (3.44,d,(815,426,360,97),_WARM)))
    if a<3.13:
        _rail(c,t,a,'回到原解压目录','启动脚本','Start-Motiquies.cmd',
              ('恢复网络','退出 PCL2','运行原脚本'),_idx(a,.59,1.63))
    else:
        _rail(c,t,a-3.13,'如果系统也弹出提示','先核对文件','不确定就停下',
              ('名称和位置','校验看 11A','安全拦截看 11'),_idx(a,4.28,5.18),_WARM)


def _recover(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'核对实例' if fr<pl.i.local[2] else '游戏主菜单')
    if not j:
        src=_clock(a,(0,2.68),(2.63,4.73),(3.12,5.55),(5.89,8.83))
        im=_raw(pl,'rchoose',src)
        cam=arrival([(0,971,535,1431),(1.18,663,694,569),(2.18,663,694,569),
                     (3.14,967,524,1226),(4.31,988,416,526)],a)
        _shot(c,im,cam,a,((.8,2.71,(546,721,128,40)),(3.63,d,(865,370,249,53))))
        _rail(c,t,a,'遇到起名框先取消','点「版本选择」','等原来的列表加载完',
              ('先找旧实例','找到就不用重装','保留旧文件夹'),_idx(a,2.32,3.88))
    elif j==1:
        im=_raw(pl,'rstart',_clock(a,(0,1.25),(3.07,3.62),(6.8,6.15)))
        cam=arrival([(0,556,289,1084),(1.36,337,211,594),(3.12,337,211,594),
                     (4.42,287,177,421)],a)
        _shot(c,im,cam,a,((.76,3.31,(175,181,146,21)),(3.74,d,(175,139,65,20),_BLUE)))
        _rail(c,t,a,'回到解压目录','再运行原脚本' if a<3.5 else '保留 patch 目录',
              '恢复目录可能在它里面',('完全退出 PCL2','Start-Motiquies.cmd','留意 patch / recovery'),
              _idx(a,1.32,3.55),_BLUE)
    else:
        im=_raw(pl,_TITLE)
        cam=arrival([(0,551,390,1120),(1.14,263,574,625),(2.82,263,574,625),
                     (4.2,235,557,557)],a)
        _shot(c,im,cam,a,((.63,3.04,(85,585,150,38)),(3.61,d,(136,526,164,42),_BLUE)))
        _rail(c,t,a,'如果之前已玩过','别删旧实例',
              '游戏能开就先看主菜单',
              ('保留旧文件夹','更新失败看 10A','导入资料看 10B'),_idx(a,1.01,3.21),_BLUE)


def _routes(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'3.5.1 实机')
    img=_raw(pl,_PATH)
    turn=pl.i.local[1]/60
    cam=arrival([(0,560,394,1120),(2.29,377,522,665),(turn-.75,377,522,665),
                 (turn+.85,286,481,639),(turn+1.62,286,481,639),
                 (turn+3.2,257,528,539)],t)
    _shot(c,img,cam,t,((.86,turn-.03,(262,562,168,42),_BLUE),
                       (turn+.43,turn+2.43,(100,397,99,37)),
                       (turn+2.83,pl.i.frames/60,(78,562,168,42))))
    if not j:
        _rail(c,t,a,'自己填地址才用','直接输入地址','平时就选上面的线路',
              ('管理员另给地址','点中间的按钮','手动填写'),_idx(a,2.11,4.23),_BLUE)
    else:
        _rail(c,t,a,'图中尚未选线路','加入服务器','选中一行后按钮才会亮',
              ('从列表选一行','看左面的按钮','加入服务器'),_idx(a,1.50,3.09))


# The two diagrams are abstract models. Nothing drawn below is placed
# inside a screenshot. Each cube is constructed from three visible faces.
from pen import form, ellipse
from math import sin, pi
_INK=0xFF123447
_TEAL=0xFF32B798
_TIDE=0xFF60C6DD
_BRICK=0xFFFFA453
_STONE=0xFFAAC7D0
_FOG=0xFFE1EDF0
_GRASS=0xFF81CC9A


def _tile(c,x,y,r,h,tint,op=1):
    if op<.01 or r<.04 or h<.001:return
    # Front point at y+r*.47, centre of the diamond at the *bottom* y.
    v=r*.47
    top=((x-r,y-h),(x,y-v-h),(x+r,y-h),(x,y+v-h))
    side=((x,y+v-h),(x+r,y-h),(x+r,y),(x,y+v))
    front=((x-r,y-h),(x,y+v-h),(x,y+v),(x-r,y))
    for points,q in ((side,.46),(front,.21),(top,0)):
        color=mat.pair(tint,_INK,q)
        form(c,points,alpha(color,op),alpha(color,op),.83)


def _lot(c,x,y,r,op=1):
    ellipse(c,x,y+.49*r,1.02*r,.36*r,alpha(_INK,.054*op))
    _tile(c,x,y,r+3,.098*r,0xFFA9C9D6,op)
    _tile(c,x,y-.089*r,r+1,.056*r,0xFFD7EBEF,op)


def _world(c,x,y,r,v,shine=1):
    # A small original seaside world. Pieces lift from one shared dock as
    # the launcher finishes. The same coast is the destination in 12C.
    _lot(c,x,y,r*5.04,1)
    base=y-r*.72
    for order in range(-4,5):
        for i in range(-2,3):
            j=order-i
            if j < -2 or j > 2:continue
            a=glide((v-.037*(order+4))/.39)
            if a<.001:continue
            dx=x+(i-j)*r
            wave=i-j>=2 or i-j>=1 and j==1
            shore=i-j==1 or (i==j and i==1)
            top=_TIDE if wave else (0xFFFFDB8E if shore else _GRASS)
            top=mat.pair(top,white,.12*((i*7+j*13)%4)/3)
            dy=base+(i+j)*r*.47
            ht=r*(.31 if wave else .80)*a
            _tile(c,dx,dy,r*.987,ht,mat.pair(top,_FOG,1-shine),a)
            if wave:
                if (i+j)%2:
                    line(c,(dx-.26*r,dy-ht-.01*r),(dx+.11*r,dy-ht-.17*r),
                         alpha(white,.82*a*shine),max(1.1,r*.071))
                continue
            if (i,j) not in ((-2,-1),(-1,1),(1,2),(0,0)):continue
            a=glide((v-.37-.028*(order+4))/.32)
            k=r*a
            if k<.05:continue
            z=dy-ht
            if (i,j)==(0,0):
                _tile(c,dx,z,.89*r,k*1.27,0xFFFFDD9F,a)
                for m in range(3):
                    _tile(c,dx,z-(1.27+.36*m)*k,(1.04-.28*m)*r,
                          k*.39,mat.pair(_BRICK,white,.18*m),a)
                for s in (1,-1):
                    _tile(c,dx+s*.55*r,z-.30*k,.18*k,.48*k,_BLUE,a)
                continue
            size={(1,2):.61,(-2,-1):1.,(-1,1):.83}[i,j]
            _tile(c,dx,z,.23*r,k*1.39*size,0xFFD38C56,a)
            for m,tone in enumerate((0xFF218974,0xFF36B18D,0xFF71D19F)):
                _tile(c,dx,z-k*size*(.97+.70*m),(.98-.246*m)*r*size,
                      k*.735*size,tone,a)


def _parcel(c,x,y,u,v):
    # A zipped stack of parts, showing a literal gap until the last block
    # joins. The gold spine continues across the *top* face like a zipper.
    _lot(c,x,y,4.51*u)
    y-=.61*u
    for h in range(3):
        for total in range(-2,3):
            for i in range(-1,2):
                j=total-i
                if not -1<=j<=1:continue
                n=h*9+3*(i+1)+j+1
                dx=x+(i-j)*u
                dy=y+.47*u*total-u*h*.935
                a=glide((v-n/30)*7.5)
                tint=(_TEAL,0xFF5BD0B7,0xFF87DFBC)[h]
                if j==0:tint=0xFFFFCB65
                if n in (14,17,20,24):tint=mat.pair(tint,white,.19)
                if a<.993:
                    _tile(c,dx,dy,.92*u,u*.90,_FOG,.28*(1-a))
                if a>.002:
                    _tile(c,dx,dy-u*1.85*(1-a),.972*u,u*.896,tint,a)
    if v>.975:
        a=glide((v-.975)/.08)
        _tile(c,x+u,y-2.35*u,.45*u,.13*u,0xFFE59234,a)


def _module(c,x,y,u,v):
    _lot(c,x,y,4.42*u)
    y-=.61*u
    # Gaps indicate the files the launcher still has to acquire. The three
    # colours correspond to the source ZIP, the loader and individual mods.
    pieces=[(-1,-1,3,0xFF80C6D4),(0,-1,2,0xFFFFBB56),(-1,0,2,_TEAL),
            (-1,1,1,0xFF85DCC7),(1,-1,1,0xFF97DDB5),(0,0,3,_TEAL),
            (0,1,2,0xFF6EACDB),(1,0,2,_BRICK),(1,1,1,0xFFFFDC96)]
    for m,(i,j,h,color) in enumerate(pieces):
        a=glide((v-m*.092)/.25)
        xx=x+(i-j)*1.21*u
        yy=y+(i+j)*.57*u
        if a<.99:_tile(c,xx,yy,1.13*u,h*u*.83,_FOG,.34*(1-a))
        for level in range(h):
            b=glide((a-.12*level)/.75)
            if b<.001:continue
            _tile(c,xx,yy-.87*level*u-(1-b)*u*1.6,1.14*u,.82*u,
                  mat.pair(color,white,.115*level),b)


def _bridge(c,x0,x1,y,growth,v):
    # The pulse sits on a short projected bridge, avoiding any progress UI.
    for k in range(8):
        q=(k+.5)/8
        p=_g(growth,.64*q,.36)
        if p<.005:continue
        x=mix(x0,x1,q)
        z=y-16*sin(pi*q)
        _tile(c,x,z,14*p,6*p,mat.pair(0xFFCBDDE1,_TEAL,_g(v,q-.08,.12)))
    if .002<v<.99:
        x=mix(x0,x1,v)
        _tile(c,x,y-12-34*sin(pi*v),20,19,_BRICK)


def _overview(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'原理示意')
    mat.card(c,63,146,1794,720,29,white,1,1.13)
    centers=(348,961,1570)
    pace=((.10,9.26),(9.52,12.98),(13.29,16.24))
    heads=(('浏览器','先下载完整 ZIP'),('启动器','补齐模组和运行环境'),('游戏里','主菜单检查自动更新'))
    colors=(_MINT,_BLUE,_MINT)
    levels=[]
    for m,(start,stop) in enumerate(pace):
        enter=arrive(t,.11+m*.13,.51)
        level=arrive(t,start,.51)*(1-_g(t,stop,.54))
        levels.append(level)
        x=centers[m]
        centered(c,heads[m][0],x,235+12*(1-enter),52,
                 mat.pair(0xFF61828E,colors[m],level),'Bold',460,enter)
        centered(c,heads[m][1],x,300+12*(1-enter),34,mat.deep,'Medium',491,enter)
        ellipse(c,x,547,210,91,alpha(colors[m],.043*level))
    _bridge(c,542,759,514,_g(t,.42,.75),_g(t,8.76,1.62))
    _bridge(c,1167,1363,514,_g(t,.53,.84),_g(t,12.42,1.39))
    for m,x in enumerate(centers):
        enter=arrive(t,.10+.13*m,.64)
        c.save()
        try:
            z=.895+.099*levels[m]
            c.translate(x,556+19*(1-enter))
            c.scale(z,z)
            if m==0:
                # A stall and a resume remain readable without a fake status box.
                progress=.06+.61*_g(t,.27,3.24)+.395*_g(t,5.84,2.98)
                _parcel(c,0,0,39,progress)
            elif m==1:_module(c,0,0,36,1.045*_g(t,9.18,3.31))
            else:_world(c,0,0,32,_g(t,12.77,2.37))
        finally:c.restore()
    # The decision follows the last completed stage, not the word "download".
    phases=((0.,'只有部分文件','看浏览器里的进度',_MINT),
            (3.43,'ZIP 还没下完','继续看 12，先试中国线路',_MINT),
            (9.44,'ZIP 下完，补文件失败','去 12A 查启动器',_BLUE),
            (13.11,'游戏打开，自动更新失败','去 10A 看失败提示',_MINT),
            (16.58,'如果文件突然消失','去 11 看拦截和隔离记录',_WARM))
    now,tag,lead,tone=max((k for k in phases if k[0]<=t),key=lambda k:k[0])
    dt=t-now
    line(c,(150,684),(1770,684),0xFFD8E9E9,2.3,_g(t,.17,.86))
    words(c,centered,dt,tag,960,739,36,mat.slate,'Medium',1530)
    words(c,centered,dt,lead,960,805,47,tone,'Bold',1530,wait=.12)


def _traveller(c,x,y):
    _lot(c,x,y+10,76)
    for s in (-1,1):
        _tile(c,x+s*13,y-s*5,14,42,0xFF337185)
    _tile(c,x,y-32,30,44,0xFF32B399)
    _tile(c,x,y-76,26,29,0xFFFFC578)
    _tile(c,x,y-101,30,12,0xFF00756D)
    _tile(c,x+14,y-96,16,4,0xFF00756D)


def _linemodel(c,t):
    # Both routes end at one world. The failed route is intentionally generic:
    # the recording cannot say that a particular city is or was unavailable.
    mat.card(c,936,146,921,720,30,white,1,1.10)
    words(c,centered,t,'多条线路，同一个世界',1396,224,44,mat.deep,'Bold',828)
    words(c,centered,t,'路径改变，玩家资料不变',1396,289,31,mat.slate,'Medium',820,wait=.25)
    center=513
    p1=_g(t,.70,1.82)
    p2=_g(t,3.58,2.14)
    for k in range(2):
        sign=(-1,1)[k]
        p=(p1*.49,p2)[k]
        tone=(_BLUE,_MINT)[k]
        for step in range(17):
            q=step/16
            x=mix(1140,1597,q)
            y=center+sign*122*sin(pi*q)
            amp=_g(t,.12+.51*q,.47)
            glow=1-glide(abs(p-q)/.17)
            col=mat.pair(0xFFCEDEE4,(_TIDE,_TEAL)[k],_g(p,q-.025,.054))
            if k==0:col=mat.pair(col,0xFFB1BDCA,_g(t,3.16,1.25))
            _tile(c,x,y,19*amp,amp*(10+glow*5),col)
        if 0<p<1 and (k or t<3.55):
            y=center+sign*122*sin(pi*p)
            _tile(c,mix(1140,1597,p),y-16,19,17,_BRICK)
    _traveller(c,1050,524)
    _world(c,1706,526,21.2,1,.69+.31*p2)
    centered(c,'你的设备',1050,624,29,mat.deep,'Bold',190)
    centered(c,'同一服务器',1706,624,29,mat.deep,'Bold',213)
    # The interrupted path and the successfully reached path have different
    # forms as well as colours. Both remain visible for colour-blind viewers.
    f=arrive(t,2.38,.43)
    if f>.01:
        dot(c,1364,374,25*f,white,alpha(_WARM,f),4)
        for s in (-1,1):
            line(c,(1355,374-9*s),(1373,374+9*s),_WARM,5,f)
        centered(c,'如果超时',1364,439,29,_WARM,'Bold',259,f)
    f=arrive(t,5.62,.35)
    if f>.01:
        dot(c,1364,622,25*f,white,alpha(_MINT,f),4)
        curve(c,[(1353,623),(1361,631),(1376,614)],_MINT,5,f)
    seq=((0.,'先试一条线路','以左图的延迟为例',_BLUE),
         (2.47,'超时，再试另一条','不用换玩家名或重装游戏',_WARM),
         (5.69,'能连上就用这一条','都超时，查网络和维护公告',_MINT))
    at,title,note,color=max((s for s in seq if s[0]<=t),key=lambda s:s[0])
    words(c,centered,t-at,title,1396,737,43,color,'Bold',824)
    words(c,centered,t-at,note,1396,802,34,mat.slate,'Medium',824,wait=.12)


def _change(pl,c,fr):
    t,j,a,d=_stage(pl,c,fr,'线路原理示意' if fr<pl.i.local[1] else '绑定页示例')
    if not j:
        rect=(89,263,791,305)
        mat.card(c,63,146,843,720,29,white,1,1.07)
        words(c,centered,a,'线路列表实拍',485,210,44,mat.deep,'Bold',792)
        # These are genuine enabled rows in the same desktop list. The old
        # button lower down is never inside the source aperture.
        im=_raw(pl,'stills/shot-07-05.png')
        c.save()
        try:
            c.clipRRect(sk.RRect.MakeRectXY(R(*rect),24,24),True)
            pr=lens(c,im,(613,633,1024),rect,(72,435,1082,400))
            closed(c,pr(149,500,916,61),a,.72,2.71,_BLUE)
            closed(c,pr(151,566,912,53),a,3.01,d,_MINT)
        finally:c.restore()
        # Magnify the adjacent row from the same frame, outside the interface.
        # No latency values, selection or test results are typed over the UI.
        q=_g(a,2.57,.50)
        yy=501 if a<2.82 else 565
        aa=abs(2*q-1)*arrive(a,.46,.52)
        line(c,(112,603),(859,603),0xFFDCEAEF,2.4,arrive(a,.18,.54))
        pic(c,im,110,638,163,89,aa,src=(154,yy,103,56))
        pic(c,im,545,638,311,89,aa,src=(865,yy,196,56))
        centered(c,'省略号表示还没显示延迟' if a<2.82 else '试试有延迟数字的另一行',
                 484,786,36,_BLUE if a<2.82 else _MINT,'Bold',780,aa)
        _linemodel(c,a)
    else:
        im=_raw(pl,'stills/shot-08-01.png')
        # Use a wide strip for this real instruction; keep the heading and
        # both lower cards outside so no partial instructions remain.
        mat.card(c,63,146,1280,720,29,white,1,1.07)
        words(c,centered,a,'连上了，游戏在等你绑定',703,253,46,mat.deep,'Bold',1190)
        box(c,107,321,1192,379,21,0xFFF3FAFB)
        rect=(109,323,1188,375)
        pos=arrival([(0,800,414,737),(1.48,800,425,581)],a)
        c.save()
        try:
            c.clipRRect(sk.RRect.MakeRectXY(R(*rect),20,20),True)
            pr=lens(c,im,pos,rect,(0,287,1600,232))
            closed(c,pr(635,420,330,80),a,.72,d,_MINT)
        finally:c.restore()
        words(c,centered,a,'先看自己的游戏画面，再复制整条指令',703,781,36,mat.slate,
              'Medium',1160,wait=.36)
        _rail(c,t,a,'出现指令就说明已连上','去 07 绑定',
              '示例数字不要照抄',
              ('看自己的验证码','按 07 完成绑定','用原名字重连'),_idx(a,2.03,4.12))


_SCENES={
    ('12',(11,37)):_overview,('12',(3,5)):_site,('12',(3,6)):_downloads,
    ('12',(3,9)):_names,('12',(12,1)):_missing,('12',(12,2)):_checksum,
    ('12',(3,21)):_unzip,('12',(3,22)):_unzip,
    ('12A',(4,9)):_retry,('12A',(4,10)):_recover,
    ('12C',(7,7)):_routes,('12C',(7,9)):_change,
    **{k:_details for k in _DETAIL}
}


def draw(pl,b,c,fr):
    scene=_SCENES.get((getattr(pl.i,'episode',''),pl.k))
    if scene is None:return False
    from director import subtitle
    c.save()
    try:scene(pl,c,fr)
    finally:c.restore()
    subtitle(c,pl.i,fr,False)
    return True
