"""Two uninterrupted classroom runs with official download pages and optional routes."""
from field_cinema import *
from types import SimpleNamespace
import json
from review_tools import icons
from reel_room import footage

def evidence(folder):
    # Curated, plain UTF-8 edit decisions, kept separate from source footage.
    return read(Path(__file__).with_name(folder+'-cuts.json'))
def classroom(a,basename):
    src=evidence(basename)
    document=Path(__file__).with_name(basename+'-timestamps.json')
    add_evidence(a,document,src['text'],src['chapters'])
class Tools(Sequence):
    def explain(self,c,e,j):
        t=j/60.
        pic(c,mat.substrate(1),0,0,W,H)
        heading(c,self.key,e,None,j,self.total,e.first+j)
        if e.id in ('choose','extras'):
            pair=e.id=='choose'
            arr=[('解压文件','explorer','文件资源管理器','sevenzip','7-Zip'),('打开网页','edge','Microsoft Edge','chrome','Chrome')] if pair else [
              ('播放电影','mplay','现有播放器','vlc','VLC'),('编辑文档','word','已有授权的 Word','libreoffice','LibreOffice')]
            lab=('电脑已有，先试一次','缺功能时再考虑')
            # Match one need to its Windows option before revealing the installed alternative.
            for col in range(2):
                x=692+781*col
                k=ss(t,.23+2*col,.78)
                hue=JADE if col==0 else OCEAN
                write(c,lab[col],x,244+24*(1-k),49,hue,'Bold',670,k,'c')
                for z,pair0 in enumerate(arr):
                    y=398+273*z
                    label=pair0[0]
                    if col==0:
                        vis=ss(t,.1+z*.27,.61)
                        write(c,label,201,y+20+17*(1-vis),48,DEEP,'Bold',234,vis,'c')
                    nm,product=pair0[1+col*2:3+col*2]
                    at=.58+2*col+.23*z
                    if col==1:
                        n=ss(t,at-.71,.8)
                        line(c,(999,y),(1171,y),alpha(0xff78a9b8,n),6,n)
                        dot(c,999+172*n,y,8,alpha(white,n),alpha(OCEAN,n),4)
                    child=ss(t,at,.71)
                    if child<=.001:continue
                    Y=y+27*(1-child)
                    mat.card(c,x-304,Y-95,608,190,25,white,child,1.08)
                    side=119*child
                    pic(c,icons()/(nm+'.png'),x-199-side/2,Y-side/2,side,side,child)
                    write(c,product,x-92,Y+16,43,DEEP,'Bold',370,child)
        else:
            # The left pane is the original error. The right pane is the Edge window that really opened.
            for row,(i,label,col) in enumerate([('E02','例如 Chrome 提示安装失败',WARM),('J03','已打开系统自带的 Edge',JADE)]):
                item=self.items[self.idx[i]]
                focus=sum(item.focus)*.5*item.rate if item.focus else item.sample(item.n*.68)
                d=ss(t,.14+1.7*row,.82);x=70+912*row;y=202+41*(1-d)
                if d<.001:continue
                c.saveLayerAlpha(None,round(255*d))
                mat.card(c,x,y,869,625,26,white,1,1.2)
                desk=(x+14,y+14,841,470)
                data_frame(item,focus,c,desk,active_area(item,desk),False)
                write(c,label,x+434,y+571,45,col,'Bold',777,1,'c')
                c.restore()
        caption(c,e.text,j,e.n,e.tone)

def build():
    a=[]
    a.append(Cue('choose','我需要安装哪些工具','电脑已经能解压、能上网，就能继续装游戏。|这里的工具都按需选择，不用全部安装。','用途对照',8*60,scene='choose',state='先认用途，缺什么再装什么'))
    site(a,'7zip',[
     (0,3.7,(435,254,870),1,'需要 7-Zip，认准 7-zip.org。|在左边找到 Download，点它打开下载列表。'),
     (3.7,9.3,(669,238,1040),4,'看电脑的「系统类型」。例如写着 x64，|就在下载列表里找 Windows x64 那一行。'),
     (9.3,0,(543,230,875),5,'同一行向左找 .exe 旁的 Download。|下载后，在浏览器下载记录里打开文件所在位置。')],'去 7-Zip 官网找对应版本')
    classroom(a,'tools')
    pos=next(i for i,e in enumerate(a) if e.id=='C01')
    chrome=[]
    site(chrome,'chrome',[
      (0,5.9,(960,532,1308),1,'想用 Chrome，再去 Google 网站。|核对页面注明的系统版本和位数。'),
      (5.9,0,(960,615,1070),2,'下载按钮在这里。按 Ctrl 和 J 看下载记录，|点文件夹图标找到安装包，文件名可能随版本变化。')],'可选浏览器的官网入口')
    a[pos].contiguous=False
    a[pos:pos]=chrome
    a.append(Cue('browser','Chrome 没装好，还能继续吗','装浏览器只是为了打开网页。已有 Edge 就能继续。|遇到报错先保留原文，不要为了安装关闭防护。','实拍回看',9*60,scene='browser',state='别为重试关闭防护',tone=OCEAN))
    a.append(Cue('extras','缺少播放器或办公软件时','比如想看视频，可以用 VLC。想写文档，可以用 LibreOffice。|这些都是按需选择的工具，安装游戏不需要它们。','用途对照',8*60,scene='extras',state=''))
    site(a,'vlc',[
       (0,5.96,(1098,442,1220),1,'VLC 的官网是 videolan.org。|先看下载按钮下的系统和位数。'),
       (5.96,0,(1031,520,918),2,'例如 64 位 Windows，点匹配的「下载 VLC」。|在浏览器的下载记录里找到安装包。')],'从 VideoLAN 获取播放器')
    site(a,'office',[
       (0,3.91,(762,287,1383),1,'缺少办公软件时，打开 libreoffice.org。|主页的 DOWNLOAD NOW 通往版本选择页。'),
       (3.91,9.82,(698,557,1165),None,'看看系统类型末尾是 x64 还是 ARM64。|这两种安装包不能凭文件大小来选。'),
       (9.82,0,(587,548,1056),5,'例如电脑是 x64，选 Windows x86-64。|如果写着 ARM64，就选对应的 ARM64 版本。')],'从 LibreOffice 官网找桌面版')
    classroom(a,'office')
    # Keep purpose, download, install and first use together. A duplicate launch
    # on another drive was a production diagnostic, not a recommended action.
    def group(*prefixes):
        return [e for e in a if e.id.startswith(prefixes)]
    blocks=[group('choose','7zip'),group('D'),group('B'),group('F','G'),group('chrome'),
            group('C'),group('E'),group('J'),group('browser','extras'),group('vlc'),
            group('K04','K05','L','M01','M02','M04','M05','M06'),group('office'),
            group('M03'),group('N','O','P','Q')]
    for block in blocks:
        if block:block[0].contiguous=False
    a=[e for block in blocks for e in block]
    for e in a:
        if e.id in ('B01','C01','C02','D01','D02','E01','K04','K05','M03'):
            e.cam=(1324,742,1048) if e.id in ('D02','C02') else (1280,672,712)
        if e.id.startswith('D'):e.state='以官网提供的 7-Zip 安装包为例'
        if e.id.startswith('E'):e.state='先记下错误，不要反复重装'
        if e.id=='M03':e.chapter='找到 LibreOffice 安装包';e.state='按用途选择，不必重复安装'
        if e.id=='M04':e.contiguous=False
        if e.id=='K04':e.chapter='找到 VLC 安装包'
        if e.id=='K05':e.chapter='找到 VLC 安装包'
    return Tools('01C','按用途找工具，装好后试一次','获取和安装常用工具',a,[
        ('start',0,0,'按需要选','能用就不必换',0,'choose'),
        ('zip',1,-.5,'解压工具','7-Zip 的安装',0,'B04'),
        ('see',2,-.5,'打开压缩包','以 ZIP 为例',0,'G06'),
        ('chrome',1,.5,'浏览器','查签名与报错',1,'C06'),
        ('edge',2,.5,'安装遇到问题','改用系统 Edge',1,'E02'),
        ('more',3,0,'其他需要','影音和办公',0,'extras'),
        ('vlc',4,-.5,'装播放器','VLC 的选项',0,'L06'),
        ('writer',4,.5,'装办公软件','应用占用提示',1,'O02'),
        ('result',5,.5,'重启后验收','打开空白文档',1,'Q07')
      ],[('start','zip'),('zip','see'),('start','chrome'),('chrome','edge'),('see','more'),('edge','more'),('more','vlc'),('more','writer'),('writer','result')],
      '以解压、上网、看视频和写文档为例。只选你需要的工具，装游戏不用把它们全装一遍。',('够用，就到这里','能打开所需的文件，就不必再装同类软件。',('02','准备第一次玩','电脑安装'),('13','问题还在','保留错误信息')),enter=13.8)
if __name__=='__main__':
    p=build()
    p.audit()
    p.render(sys.argv[1:] or None)
