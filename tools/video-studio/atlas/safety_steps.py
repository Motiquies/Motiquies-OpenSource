"""Three Windows help films, using only original captures.

Every outline has the same native coordinates and transform as its source.
The two 64-character rows are real pixels. The magnifier reads the selected
eight positions in each of the two captures. Neither value is typed or redrawn.
No example is an instruction to trust another file with the same spelling.
"""
from pen import (alpha, arrow, box, centered, curve, dot, line, loadpic,
                 tx, white)
import cinema
import folio as mat
from choreography import arrive, glide, group, words
from mobile_steps import (_screen, _ring, _link, _from, _plate,
                          SEA, IND, INK, SUB)
from rescue_guide import _raw, _clock

WARN=0xFFA64225
GOLD=0xFF9F5F0E
LEFT=(67,154,1131,698)
FIRE='stills/shot-04-20.png'
SEC='footage/protection.png'
HISTORY='footage/history.png'
ROUTES='../../current/routes.png'
PROMPT=(723,327,473,375)
RUN=(981,549,89,28)
PUBLISHER=(814,448,125,27)
COMMAND=(176,178,179,22)
FIRE_NAME=(133,189,252,27)
FIRE_PATH=(133,245,408,42)
PUBLIC=(36,358,528,42)
PRIVATE=(36,313,210,27)
REMOTE=(380,700,492,21)
LOCAL=(128,165,512,21)
ZIP_FILE=(373,799,267,42)
PATH_END=(891,160,272,31)


def _open(pl,c,fr,tag='操作示例',heading=None,hints=None):
    i=pl.i
    j,age,span=cinema.where(i,fr)
    t=fr/60
    mat.bed(c,i.ch,t)
    if hints is None:hints=i.keys
    mat.head(c,i,heading or i.heading,hints[min(j,len(hints)-1)],
             i.role,tag,t,0,fr/i.frames)
    return t,j,age,span


def _rail(c,t,title,lead,steps,foot,times=(.3,2.2,4.1),hue=SEA):
    """Moving index beside the photograph, never over the active controls."""
    mat.card(c,1235,151,618,704,27,white,1,1.1)
    words(c,centered,t,title,1544,229,43,INK,'Bold',543)
    words(c,centered,t,lead,1544,295,30,hue,'Medium',537,wait=.13)
    for p,(s,a) in enumerate(zip(steps,times)):
        y=389+106*p
        if p:
            line(c,(1306,y-84),(1306,y-22),alpha(hue,.29),4)
            line(c,(1306,y-84),(1306,y-22),hue,4,glide((t-a+.43)/.51))
        q=arrive(t,.12+p*.11,.34)
        on=arrive(t,a,.32)
        selected=on*(1-arrive(t,times[p+1],.33) if p+1<len(times) else 1)
        box(c,1345,y-36,473,72,17,alpha(hue,selected*.085))
        dot(c,1306,y,21,white,alpha(hue,.35),2,q)
        dot(c,1306,y,21*on,hue)
        centered(c,str(p+1),1306,y-1,24,white if on>.7 else hue,'Bold',35,q)
        words(c,centered,t,s,1580,y,32,hue if selected>.5 else INK,
              'Bold' if selected>.5 else 'Medium',446,wait=.12+p*.11)
    line(c,(1282,689),(1808,689),0xFFD8E7E9,2,glide(t/.75))
    words(c,centered,t,foot,1544,763,31,hue,'Bold',533,wait=.54)


def _capture(c,im,t,moves,marks=(),slot=LEFT):
    p=_screen(c,im,t,moves,slot)
    for a,b,rect,col in marks:
        _ring(c,p,rect,t,a,b,col,slot)
    return p


def _sample(c,img,src,x,y,w,h,t,a,tint,title,rect=None,mark_at=None):
    """Unmodified source strip on a white sheet."""
    q=arrive(t,a,.41)
    if q<=.001:return
    group(c,q,y=17,anchor=(x+w/2,y+h/2),scale=.03)
    mat.card(c,x,y,w,h,24,white,1,1.08)
    tx(c,title,x+43,y+59,33,tint,'Bold','l',w-83)
    sw=min(w-80,(h-105)*src[2]/src[3])
    l,u,d,e=_from(c,img,src,x+w*.5,y+(h+76)*.5,sw,11)
    if rect:
        z=d/src[2]
        at=mark_at if mark_at is not None else a+.32
        v=arrive(t,at,.26)
        if v>0:
            x0,y0,r,b=rect
            cinema.atom(c,l+(x0-src[0])*z,u+(y0-src[1])*z,r*z,b*z,t-at,v,tint)
    c.restore()


def _extensions(pl,c,fr):
    t,j,a,d=_open(pl,c,fr,'从下载到解压')
    im=_raw(pl,'rext',_clock(t,(0,18.47),(5,21.04),(12.74,24.2)))
    _sample(c,im,(142,78,574,90),68,152,1131,297,t,0,IND,
            '下载完成，先看文件名的结尾',(373,144,27,21),.81)
    if t>.91:
        out=_raw(pl,'rfolders',min(19.12,16.32+(t-.91)*.37))
        _link(c,(626,451),(626,502),t,.91,.5,SEA)
        _sample(c,out,(132,41,514,169),68,506,1131,348,t,1.33,SEA,
                '解压后的文件夹里，才会看到启动脚本',COMMAND,3.28)
    if not j:
        _rail(c,t,'分清两个步骤','本次下载的是 PCL2 便携版',
              ('收到的包以 .zip 结尾','解压到独立的文件夹','里面有 .cmd 启动脚本'),
              '陌生下载器或多出 .exe 就停',(.35,2.28,3.72),IND)
    else:
        _rail(c,a,'出现额外要求先停','解压这个包无需付费或密码',
              ('不付费，不交密码','保持安全防护开启','回官网下载页核实文件'),
              '拿不准就把提示发给管理员',(.18,1.92,3.84),WARN)


def _publisher(pl,c,fr):
    t,j,a,d=_open(pl,c,fr,'Windows 提示')
    im=_raw(pl,'rstart',_clock(t,(0,7.91),(1.21,9.12),(14.6,14.51)))
    _capture(c,im,t,[(.44,.93,PROMPT,(640,282,640,466)),
                     (3.15,.93,PUBLISHER,(735,313,442,347)),
                     (7.36,.78,PROMPT,(650,297,617,422))],
             [(1.26,3.18,(733,334,135,26),IND),
              (3.78,7.18,PUBLISHER,GOLD),
              (7.92,10.27,(820,422,352,26),IND),
              (10.27,12.68,(813,498,357,27),IND),
              (12.68,14.55,(789,647,385,49),GOLD)])
    if not j:
        _rail(c,a,'先看窗口标题','打开文件 · 安全警告',
              ('这次打开的是 .cmd','发行商显示未知发布者','脚本没有数字签名'),
              '只凭这一行还不能判断安全',(.13,3.3,5.2),GOLD)
    else:
        _rail(c,a,'还要核对三件事','只看到未签名提示时',
              ('从 Motiquies 官网下载','ZIP 的校验值一致，见 11A','文件名和解压路径都对'),
              '明确报出威胁就停止并保留隔离',(.1,2.21,4.15),IND)


def _verified(pl,c,fr):
    # Match the stationary dialog in two recordings. The entire click, shell
    # launch and PCL logo then play at native speed from rverified.
    t,j,a,d=_open(pl,c,fr,'启动实录',
                  hints=('在解压后的目录中启动','仅核对通过后运行','区分推广和威胁提示'))
    im=(_raw(pl,'rstart',t+1.18) if t<12.4 else _raw(pl,'rverified',t-8.4))
    _capture(c,im,t,[(.57,.92,COMMAND,(26,42,774,364)),
                     (4.21,.83,COMMAND,(131,48,459,259)),
                     (5.98,.86,None,None),
                     (7.06,.88,PROMPT,(632,286,647,435)),
                     (14.46,.98,None,None),
                     (15.74,.87,(176,119,484,110),(30,42,1039,507)),
                     (19.4,.89,None,None),
                     (21.04,.77,(885,474,153,161),(625,323,664,473))],
             [(1.32,5.98,COMMAND,SEA),(7.87,9.23,(731,335,138,25),IND),
              (9.3,10.73,(818,422,353,27),IND),
              (10.75,12.57,PUBLISHER,GOLD),(12.62,14.55,RUN,SEA)])
    if j==0:
        _rail(c,a,'从文件夹启动','先确认已解压便携包',
              ('找到 Start-Motiquies.cmd','双击这一个启动脚本','等 Windows 提示出现'),
              '别双击同目录里的 modpack.zip',(.43,4.4,6.18),IND)
    elif j==1:
        _rail(c,a,'这次只提示未签名','来源、ZIP 校验值和路径已核对',
              ('核对脚本文件名','确认没有威胁告警','本例才点击「运行」'),
              '有疑问就选「取消」',(.14,2.9,5.32))
    else:
        _rail(c,a,'等启动器打开','有威胁提示时先停下',
              ('黑色窗口会自动运行','这里核对启动器，别和 ZIP 比','等 PCL2 标志出现'),
              '推广可跳过，威胁要停下核实',(.21,2.48,5.41),IND)


def _missing(pl,c,fr):
    t,j,a,d=_open(pl,c,fr,'文件夹与保护历史',
                  hints=('先记文件名和时间','找刚才提示的软件','核对记录后求助'))
    if not j:
        im=_raw(pl,'rfolders',_clock(a,(0,16.31),(6.9,19.14)))
        _capture(c,im,t,[(.29,.8,COMMAND,(42,0,687,420)),
                         (2.79,.95,COMMAND,(137,36,391,211))],
                 [(1.1,3.1,(135,46,327,27),IND),(3.3,d,COMMAND,IND)])
        _rail(c,a,'这里文件还在','用正常目录对照自己的情况',
              ('先找到实际解压的目录','看缺的是哪一个文件','记下消失的大致时间'),
              '缺少启动脚本也别反复重装',(.14,2.87,4.97),IND)
    elif j==1:
        im=loadpic(SEC)
        _capture(c,im,a,[(.47,.96,(0,168,190,31),(0,12,726,471)),
                         (3.75,.84,(352,382,111,26),(157,188,522,321))],
                 [(1.3,3.75,(6,167,161,34),IND),(4.51,d,(352,382,105,25),SEA)])
        _rail(c,a,'先找发出提示的软件','这里用 Windows 安全中心举例',
              ('打开病毒和威胁防护','找到当前威胁下方的蓝字','点「保护历史记录」'),
              '其他软件可能叫隔离区或处理记录',(.14,2.76,4.3))
    else:
        im=loadpic(HISTORY)
        _capture(c,im,a,[(.26,.84,(357,47,224,49),(0,8,877,442)),
                         (2.3,.84,(357,141,90,26),(271,18,492,266))],
                 [(1.08,2.75,(357,47,224,49),IND),(3.1,d,(357,141,90,26),IND)])
        _rail(c,a,'这台机器没有记录','如果你的电脑有拦截记录',
              ('核对时间、路径和检测名称','保留处理结果，先别还原','遮住隐私后截图求助'),
              '去 13 看怎样反馈',(.14,2.65,5.1),GOLD)


def _file(pl,c,fr):
    t,j,a,d=_open(pl,c,fr,'以 PCL2 便携包为例',
                  hints=('官网和本机选同一份 ZIP','校验只对照下载内容'))
    im=_raw(pl,'rdownload',_clock(t,(0,.79),(6.5,1.77),(13.35,2.18)))
    if not j:
        p=_capture(c,im,a,[(.29,.74,(350,353,321,42),(286,303,740,575)),
                           (2.11,.73,ZIP_FILE,(302,565,713,322))],
                   [(1,2.15,(352,354,329,44),IND),
                    (2.94,4.54,ZIP_FILE,IND),(4.6,d,REMOTE,SEA)])
        loc=_raw(pl,'rext',min(22.71,18.53+a*.68))
        _sample(c,loc,(174,112,235,56),1236,152,617,248,a,.25,IND,
                '本机下载目录',(193,143,206,21),2.78)
        if a>2.92:
            x,y,w,h=p(ZIP_FILE)
            # Clear the actual digest and all website controls horizontally,
            # then follow the thin gutter between the two sheets.
            sx,sy=x+w+15,y+h/2
            anim=glide((a-2.92)/.8)
            path=[(sx,sy),(1190,sy),(1215,sy,1216,sy-8,1216,sy-26),
                  (1216,344),(1216,325,1219,318,1234,318)]
            curve(c,path,alpha(IND,.66),3.6,anim)
            dot(c,1234,318,5.6,IND,q=glide((anim-.81)/.18))
        mat.card(c,1236,437,617,414,23,white,1,1.09)
        for k,(txt,col,lbl) in enumerate((('同一版本','3.5.0',IND),
                                          ('同一包型','PCL2 便携版',IND),
                                          ('同一份 ZIP','核对 SHA-256',SEA))):
            y=528+112*k
            words(c,tx,a,txt,1287,y,31,SUB,'Medium','l',220,wait=.36+.64*k)
            words(c,tx,a,col,1792,y,34,lbl,'Bold','r',284,wait=.74+1.06*k)
            if k<2:line(c,(1288,y+44),(1796,y+44),0xFFD9E9EA,2,glide((a-.48-k*.7)/.5))
    else:
        # Clearly separate actual no-events history from conditional advice.
        _capture(c,loadpic(HISTORY),a,
                 [(.29,.88,(357,46,212,52),(34,0,845,417)),
                  (2.33,.76,(356,141,99,24),(194,14,605,326))],
                 [(1.16,2.37,(357,46,212,52),IND),(3.1,d,(356,141,99,24),IND)])
        _rail(c,a,'校验值相同也要看警告','这里没有检测记录',
              ('若已报出威胁，保留隔离','记下提示和检测名称','交给管理员核实'),
              '不要用校验结果替代安全检测',(.12,2.05,4.07),WARN)


def _result(pl,c,fr):
    t,j,a,d=_open(pl,c,fr,'同一份 3.5.0 便携包',
                  hints=('计算完成后找 Hash','回到官网找相同文件名'))
    # rcheck's output first appears at 22.467 and Explorer returns at 24.267.
    # Compress only the wait. Hold on the genuine result for the next close-ups.
    im=_raw(pl,'rcheck',_clock(t,(0,14.69),(2.38,22.3),(2.88,22.8),
                                    (6.53,23.33),(13.33,23.96)))
    if not j:
        _capture(c,im,t,[(-1,.3,None,(0,0,1073,581)),
                         (2.88,.85,LOCAL,(31,68,724,351))],
                 [(.37,2.44,(139,97,855,29),IND),(2.91,4.27,(122,132,49,25),SEA),
                  (4.31,d,LOCAL,SEA)])
        _rail(c,a,'看蓝色窗口里的结果','计算等待时间已缩短',
              ('按回车后等结果出现','找到 Hash 这一列','读它正下方的 64 个字符'),
              '字母大写和小写都可以',(.15,2.6,4.25),IND)
    else:
        web=_raw(pl,'rdownload',_clock(a,(0,.85),(6.82,2.13)))
        _capture(c,web,a,[(-1,.2,(345,347,365,56),(292,296,719,591)),
                          (1.36,.8,ZIP_FILE,(313,594,693,323))],
                 [(.22,1.42,(350,356,323,41),IND),(2.06,4.16,ZIP_FILE,IND),
                  (4.32,d,REMOTE,SEA)])
        _sample(c,im,PATH_END,1234,152,619,201,a,0,IND,'本机路径末尾的文件名')
        _sample(c,web,ZIP_FILE,1234,375,619,201,a,.58,IND,'官网列出的文件名')
        _link(c,(1543,354),(1543,375),a,1.74,.42,IND)
        mat.card(c,1234,601,619,247,22,white,1,1.1)
        words(c,centered,a,'同一版、同一个包',1544,683,37,SEA,'Bold',559,wait=1.82)
        words(c,centered,a,'下一幕可暂停，八位一组核对',1544,767,30,INK,'Medium',560,wait=3.25)


def _compare(pl,c,fr):
    # Sources are held at the two verified frames, not an illustrative hash.
    t,j,a,d=_open(pl,c,fr,'可暂停核对','同一份 ZIP，逐段核对',
                  ('每组八位，按顺序看','任一位不符都先停'))
    pair=(_raw(pl,'rdownload',1.3),_raw(pl,'rcheck',22.83))
    top=151
    mat.card(c,67,top,1786,341,25,white,1,1.07)
    words(c,tx,t,'Motiquies-3.5.0-PCL2-portable.zip',115,216,37,INK,'Bold','l',1222)
    words(c,tx,t,'例如这里',1799,215,31,SUB,'Medium','r',288,wait=.2)
    left,width=356,1432
    cell=width/8
    block=(t-1.25)/1.10
    idx=max(0,min(7,int(block)))
    arrived=block-idx
    done=arrive(t,10.16,.53)
    for k,(im,src,name,tint) in enumerate(zip(pair,(REMOTE,LOCAL),
                                               ('官网','本机 Hash'),(SEA,IND))):
        y=298+110*k
        words(c,centered,t,name,199,y,34,tint,'Bold',208,wait=.18+k*.12)
        group(c,arrive(t,.14+k*.13,.37),y=8)
        _,_,_,h=_from(c,im,src,left+width/2,y,width,5)
        for digit in range(8):
            x=left+digit*cell
            mark=arrive(t,1.17+digit*1.1,.22)
            if mark>0:
                line(c,(x+3,y+h*.5+13),(x+cell-3,y+h*.5+13),
                     tint,4,mark)
            if digit:line(c,(x,y+h*.5+2),(x,y+h*.5+8),SUB,1.6)
        c.restore()
    at=left+cell*(idx-(1-glide(arrived/.23) if idx else 0))
    flash=(1-done)*arrive(t,.81,.32)
    if flash>0:
        box(c,at-4,251,cell+8,205,12,None,alpha(SEA,flash),4)
        line(c,(at+cell/2,458),(at+cell/2,503),alpha(SEA,flash*.5),3)
    # The magnified strip has exactly the same native span as the moving bracket.
    mat.card(c,67,527,1057,325,25,white,1,1.07)
    for k,(im,src,name,tint) in enumerate(zip(pair,(REMOTE,LOCAL),
                                               ('官网','本机'),(SEA,IND))):
        y=627+127*k
        centered(c,name,184,y,34,tint,'Bold',157)
        x,sy,w,h=src
        # Pan by the true source distance and let the bracket move with it.
        offset=(at-left)/width*w
        _from(c,im,(x+offset,sy+2,w/8,h-4),670,y,420,9)
    mat.card(c,1151,527,702,325,25,white,1,1.07)
    if done<1:
        q=1-done
        centered(c,'第 '+str(idx*8+1)+' 至 '+str(idx*8+8)+' 位',
                 1501,611,45,INK,'Bold',586,q)
        for p in range(8):
            mark=arrive(t,1.25+p*1.1,.28)
            box(c,1252+63*p,667,52,13,6,alpha(SEA,.13*q))
            if mark:box(c,1252+63*p,667,52*mark,13,6,alpha(SEA,q))
        centered(c,'上下对照，不漏一位',1501,757,32,SUB,'Medium',625,q)
    if done>0:
        group(c,done,y=17)
        centered(c,'本例 64 位全部一致',1501,605,43,SEA,'Bold',631)
        centered(c,'你的结果不同就换线路重下',1501,688,32,INK,'Medium',625)
        centered(c,'已有威胁告警时，仍要保留隔离',1501,767,30,WARN,'Bold',618)
        c.restore()


def _firewall(pl,c,fr):
    t,j,a,d=_open(pl,c,fr,'原始弹窗，未作选择',
                  hints=('认准这次启动的程序','只玩服务器先取消'))
    im=loadpic(FIRE)
    _capture(c,im,t,[(.48,.66,FIRE_NAME,(9,62,614,360)),
                     (2.45,.8,FIRE_PATH,(90,119,508,259)),
                     (5.48,.9,PUBLIC,(6,81,624,426)),
                     (7.6,.76,PUBLIC,(22,190,586,262)),
                     (10.3,.85,(517,472,93,34),(173,246,466,281))],
             [(.98,2.46,FIRE_NAME,IND),(3.04,5.66,FIRE_PATH,IND),
              (6.94,10.15,PUBLIC,WARN),(11.04,14.04,(517,472,93,34),IND)])
    if not j:
        _rail(c,a,'先认准这一个 Java','提示出现时你刚启动了什么',
              ('名称是 OpenJDK','路径末尾是 java.exe','和启动器选用的路径核对'),
              '程序对不上，先取消',(.15,2.51,4.68),IND)
    else:
        _rail(c,a,'不要照着图勾选','原图中的公用网络还勾着',
              ('图中默认勾了公用','只进服通常不用开入站','先点右下角「取消」'),
              '回游戏试试能否正常进服',(.2,2.42,4.15),WARN)


def _after_cancel(pl,c,fr):
    t,j,a,d=_open(pl,c,fr,'进服示例' if 9<=fr/60<18.3 else '弹窗实拍')
    if not j:
        im=loadpic(FIRE)
        _capture(c,im,a,[(-1,.5,PUBLIC,(12,137,601,337)),
                         (3.26,.8,PRIVATE,(0,167,448,271)),
                         (6.13,.82,PRIVATE,(0,170,553,273))],
                 [(.31,3.32,PUBLIC,WARN),(3.93,8.64,PRIVATE,IND)])
        _rail(c,a,'图中仍是初始状态','只有确需接收入站连接时',
              ('先取消勾选公用网络','确认家里网络可信且为专用','这时才只选专用并允许'),
              '只进服的玩家可以直接取消',(.14,3.25,6.55),GOLD)
    elif j==1 and a<4.1:
        im=loadpic(ROUTES)
        _capture(c,im,a,[(.27,.78,(89,313,626,233),(19,206,738,481))],
                 [(.91,2.53,(95,315,602,233),IND),(2.62,4.04,(78,562,169,42),SEA)])
        _rail(c,a,'先试平时的进服步骤','这张图里还没选中线路',
              ('选中一条线路','再点「加入服务器」','看能不能进入世界'),
              '能正常进服，不必改防火墙',(.11,1.77,3.1))
    elif j==1:
        # Original walking capture, not a simulated successful connection.
        dt=a-4.1
        im=_raw(pl,'rlessonWalk',.55+dt)
        slot=(67,155,1226,690)
        mat.card(c,63,151,1234,698,24,white,1,1.12)
        _plate(c,im,(192,124,1536,864),slot,20)
        mat.card(c,1328,154,525,692,24,white,1,1.12)
        words(c,centered,dt,'进入世界后',1590,263,41,INK,'Bold',449)
        words(c,centered,dt,'原始游戏实录',1590,338,29,IND,'Medium',451,wait=.19)
        line(c,(1393,410),(1786,410),0xFFD8E8E9,2,glide((dt-.14)/.62))
        words(c,centered,dt,'能正常走动和游玩',1590,523,38,SEA,'Bold',462,wait=.51)
        arrow(c,1589,584,1589,646,SEA,4,glide((dt-.72)/.73))
        words(c,centered,dt,'保持原来的设置',1590,724,38,INK,'Bold',459,wait=1.3)
    else:
        # Reuse just the two real program fields, never present these as a
        # specific third-party security product's UI or as a changed setting.
        im=loadpic(FIRE)
        _sample(c,im,(73,182,374,61),67,155,1131,293,a,0,IND,
                '以刚才的 Windows 弹窗为例，先核对名称',FIRE_NAME,.84)
        if a>1.25:
            _link(c,(630,449),(630,491),a,1.25,.56,IND)
            _sample(c,im,(118,239,436,53),67,495,1131,351,a,1.67,IND,
                    '再核对完整路径，不能只看 java.exe',FIRE_PATH,2.58)
        _rail(c,a,'另一种情况','安全软件单独询问程序能否联网',
              ('核对程序名和来源','和启动器的 Java 路径对照','只允许已核实的联网请求'),
              '报出威胁名称时，停下看 11',(.18,2.15,5.67),IND)


def _access(pl,c,fr):
    t,j,a,d=_open(pl,c,fr,'入口实拍与路径说明')
    if not j:
        _capture(c,loadpic(SEC),a,
                 [(.33,.89,(3,244,165,37),(0,0,668,456)),
                  (2.34,.94,(3,244,165,37),(0,118,404,251))],
                 [(1.18,d,(3,244,166,39),SEA)])
        _rail(c,a,'从左边的菜单进入','图里还在「病毒和威胁防护」',
              ('打开 Windows 安全中心','选「防火墙和网络保护」','再选「允许应用通过防火墙」'),
              '正常进入游戏时无需改设置',(.13,2.16,4.64))
    elif j==1:
        _capture(c,loadpic(FIRE),a,
                 [(-1,.6,FIRE_NAME,(3,67,617,388)),
                  (2.67,.8,FIRE_PATH,(101,167,464,215)),
                  (5.54,.88,FIRE_PATH,(75,154,540,285))],
                 [(.22,2.76,FIRE_NAME,IND),(3.29,6.37,FIRE_PATH,IND),
                  (6.64,d,(354,263,64,22),GOLD)])
        _rail(c,a,'名字相同也要比路径','左图是启动时的提示，供核对',
              ('有必要才点「更改设置」','选中目标程序，看详细信息','从盘符开始比对整个路径'),
              '不能只凭 java.exe 就放行',(.1,2.49,5.73),IND)
    else:
        # No modified settings or fake app-list screenshot. Show the actual
        # path to distinguish an inbound exception from a normal join.
        if a<5.19:
            _capture(c,loadpic(FIRE),a,
                     [(-1,.6,FIRE_PATH,(21,77,611,413)),
                      (1.16,.79,FIRE_PATH,(70,131,523,263))],
                     [(.19,4.92,FIRE_PATH,IND)])
            _rail(c,a,'只改需要的那一项','图中仍是原始提示，未作修改',
                  ('先确认有入站需要','只为这个程序选适用网络','在设置里点「确定」'),
                  '受管理的电脑请找管理员',(.14,1.6,3.23),GOLD)
        else:
            _capture(c,loadpic(ROUTES),a-5.19,
                     [(.44,.72,(81,310,634,236),(19,219,738,461))],
                     [(1.17,4.03,(92,315,608,231),IND)])
            _rail(c,a-5.19,'回游戏验证','先用刚才那条线路再试一次',
                  ('选原来的线路','再加入服务器','仍然超时去 12C'),
                  '保留报错，去 13 看怎样反馈',(.09,1.34,2.53),IND)


_SCENES={
    ('11',(3,10)):_extensions,('11',(3,11)):_publisher,
    ('11',(3,24)):_verified,('11',(3,25)):_missing,
    ('11A',(3,14)):_file,('11A',(3,19)):_result,('11A',(3,20)):_compare,
    ('11B',(4,20)):_firewall,('11B',(4,23)):_after_cancel,
    ('11B',(4,24)):_access,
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


# Keep cue durations and episode boundaries intact. Shared sources in the
# installation films retain their own captions.
_COPY={
    ('11A',(3,20)):('同一份 ZIP，逐段核对',('每组八位，按顺序看','任一位不符都先停'),
        '把官网和本机的结果对齐，每次比八位。字母大小写不影响结果。哪怕只差一位，也先别打开。',
        '本例 64 位一致。你的结果若不同，先核对版本和包型，再换线路重下。已有威胁提示仍要保留隔离。'),
    ('11B',(4,20)):('防火墙该怎么选',('认准这次启动的程序','只玩服务器先取消'),
        '先看名称和完整路径，确认是刚启动游戏用的 Java。这里显示 OpenJDK，路径末尾是 java.exe。',
        '图中默认勾了公用，别照着选。只想加入服务器，通常不需要接收入站连接，先点「取消」再试。'),
    ('11B',(4,23)):('如果点错了怎么办',('初始选项不要照抄','能进服就不用改','第三方联网提示'),
        '只有确实需要别人连到你的电脑，才考虑允许。取消勾选「公用网络」，确认家里网络可信且属于专用，再只选「专用网络」。',
        '没弹窗，或者已经点过「取消」，先试着加入服务器。游戏会主动连接，能正常进去就不用改设置。',
        '如果安全软件另问是否允许程序访问网络，先核实来源和完整路径。确认是这次游戏用的 Java，再允许它联网。'),
    ('11B',(4,24)):('需要重新检查权限时',('从安全中心进入','核对这一个 Java','保存后重试'),
        '确实要检查时，在 Windows 安全中心选「防火墙和网络保护」，再点「允许应用通过防火墙」。',
        '需要更改时才点「更改设置」。选中程序，打开「详细信息」，从盘符开始核对完整路径。同名的 Java 可能装在不同位置。',
        '只给需要接收入站连接的那一项勾选适用网络，点「确定」后再试。受学校或单位管理的电脑请找管理员。'),
}


def install():
    import trail_plan
    from functools import wraps
    if getattr(trail_plan,'_safety_captions',False):return
    before=trail_plan.revise_item
    @wraps(before)
    def revised(i):
        i=before(i)
        edit=_COPY.get((getattr(i,'episode',''),(i.ch,i.index)))
        if edit:
            heading,keys,*subs=edit
            if not len(i.sub)==len(subs)==len(keys):
                raise ValueError((i.episode,i.ch,i.index,'cue count changed'))
            i.heading=i.title=heading
            i.keys=list(keys)
            i.sub=subs
        return i
    trail_plan.revise_item=revised
    trail_plan._safety_captions=True
