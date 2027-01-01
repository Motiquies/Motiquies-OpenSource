"""Optional follow-up after ordinary removal. Only observed scans; no cleanup automation."""
from field_cinema import *
from field_protection import ticket,ribbon
from reel_room import footage
from field_locator import FILE as LOCATOR,extend,result_pair,site_branch

SRC=SOURCE/'repair-08-shortlist-clean.mp4'
BOOK={
 'D':('要复查时，先认清两个文件','扫描程序和弹窗定位用途不同',OCEAN),
 'E':('等待扫描','保持现有防护',OCEAN),
 'F':('读懂扫描结果','空白表示没有匹配项',JADE),
}
# source seconds, composition centre and width, timed highlight, click when actually observable
FLOW=[
 ('D01',537.40,541.56,(1283,574,982),(537.73,541.32),(1030,519,201,50),(),'上面是放名单的 Data 文件夹，下面是程序。|这两项要留在一起。'),
 ('D02',541.56,547.08,(1283,574,982),(541.79,546.77),(1030,519,103,23),(),'这份程序没有数字签名。|来源不清或收到风险提示，都先停下。'),
 ('D03',547.08,548.91,(1283,574,982),(547.32,548.53),(1030,542,184,23),(548.4,548.58),'要扫描时，打开 SoftCnKiller 主程序。|「弹窗定位」只用来查某个窗口。'),
 ('E01',548.91,555.57,(1245,761,1108),(549.27,555.39),(893,839,228,28),(),'左下角会显示正在检查的项目。|等文字变成「扫描完毕」。'),
 ('F01',555.57,561.47,(1377,668,1182),(555.82,561.3),(894,838,110,30),(),'现在扫描完毕，列表是空的。|这只说明本次没有列出匹配项。'),
 ('F02',561.47,567.34,(1377,668,1182),(561.81,567.15),(895,506,941,43),(),'列表若有结果，先核对文件路径和厂商。|不认识的条目先留着，别全选处理。'),
 ('F03',567.34,573.85,(1377,668,1182),(567.58,573.53),(893,479,474,31),(),'拿不准，先截下软件名并遮住个人路径，再请人帮忙。|别随手删除服务、驱动或启动项。'),
]

class Check(Sequence):
    def explain(self,c,e,j):
        pic(c,mat.substrate(1),0,0,W,H)
        heading(c,self.key,e,None,j,self.total,e.first+j)
        t=j/60.
        if e.id=='source':
            # Use the actual popup, then reveal its owning path. No preparatory OS steps.
            q=ss(t,.07,.74)
            p=ss(t,2.45,1.03)
            for i,(frame,area,head,sub) in enumerate([
                (10827,(994,489,960,495),'只写「关于」，认不出是谁？','例如这个播放器窗口'),
                (11854,(555,575,415,218),'看它属于哪个程序','文件名和产品名一起看')]):
                a=q if i==0 else p
                if a<=.001:continue
                x=80+935*i;y=296+(1-a)*32
                write(c,head,x,y-35,46,DEEP,'Bold',815,a)
                mat.card(c,x,y,816,449,30,white,a,1.15)
                image=photo(LOCATOR,frame,area)
                cover(c,image,x+13,y+13,790,423,21,a)
                write(c,sub,x+406,y+516,38,JADE,'Medium',792,a,'c')
            ribbon(c,903,519,1007,519,ss(t,1.75,1.21),JADE)
        elif e.id=='compare':result_pair(c,e,j)
        elif e.id=='site':site_branch(c,e,j)
        elif e.id=='rule':
            # Tie the folder printed on the real screen to the result, not to a lab procedure.
            q=ss(t,.03,.7)
            write(c,'没有列出程序，为什么还有弹窗？',111,263,52,DEEP,'Bold',1697,q)
            for i,(frame,area,title,tag) in enumerate([
                (round(539.9*30),(1012,479,479,128),'工具依照名单辨认软件','使用前，从原作者处更新名单'),
                (round(568*30),(888,494,975,271),'不在名单里的，可能查不到','空白结果不能证明没有风险')]):
                a=ss(t,.41+2.6*i,.75)
                if a<=.001:continue
                x=96+915*i;y=344+32*(1-a)
                mat.card(c,x,y,793,273,22,white,a,1.15)
                im=photo(SRC,frame,area)
                pic(c,im,x+14,y+30,765,765*im.height()/im.width(),a)
                write(c,title,x+396,y+376,42,DEEP,'Bold',764,a,'c')
                write(c,tag,x+396,y+447,35,JADE if i==0 else WARM,'Medium',764,ss(t,1.84+i*3,.83),'c')
            ribbon(c,898,481,1005,481,ss(t,2.18,.81),JADE)
        else:
            write(c,'不用的软件，从系统里卸载',105,265,59,DEEP,'Bold',1429,ss(t,.1,.55))
            for i,(name,sub,sec,crop) in enumerate([
                ('记下软件名称','先判断自己是否还需要它',1937,(849,388,327,406)),
                ('回到应用列表','确认不需要，再正常卸载',293.1,(466,664,464,144)),
                ('重启后再复查','仍有弹窗，保留截图求助',394.6,(1,1095,262,156)),
            ]):
                d=ss(t,.23+i*1.71,.73)
                cx=351+i*612; y=482
                if not d:continue
                # The branch is an editorial explanation, not a reconstruction of the OS.
                if i:
                    ribbon(c,cx-352,y,cx-260,y,ss(t,i*1.71-.56,.81),JADE)
                im=photo(LOCATOR,11854,(555,575,419,210)) if i==0 else photo(SOURCE/'repair-04-provider.mp4',round(sec*30),crop)
                ticket(c,im,cx-264,349,528,268,d,JADE)
                write(c,name,cx,702,46,DEEP,'Bold',538,d,'c')
                write(c,sub,cx,769,34,TEXT,'Medium',549,d,'c')
        caption(c,e.text,j,e.n,e.tone)
def build():
    a=[Cue('source','窗口没写软件名怎么办','玩游戏时，屏幕上突然多出一个窗口。谁打开的？|以 VLC 播放器为例，看怎样从窗口查到软件名。','举例',9*60,scene='source',state='VLC 是正常软件，仅用作例子')]
    extend(a)
    a.append(Cue('endcheck','找到了软件，该怎么处理','例如不用的桌面助手，可以从「设置 → 应用」正常卸载。|重启后还有弹窗，记下出现时间、软件名和遮好隐私的截图。','应用弹窗',11*60,scene='check',state='先确认用途，别删个人资料'))
    a.append(Cue('rule','想再查一遍？先了解名单','已找到并解决问题，就不必额外扫描。|想用 SoftCnKiller 复查，先从原作者处更新名单。','可选',11*60,scene='rule',state='以 SoftCnKiller 为例',tone=OCEAN))
    for i,t0,t1,cam,focus,r,tap,text in FLOW:
        n=round(max(2.50,len(text.replace('|',''))/7.45+.44,t1-t0)*60)
        speed=(t1-t0)*60/n
        title,state,tone=BOOK.get(i,BOOK[i[0]])
        if i=='F02':state='有结果先查来源'
        if i=='F03':state='拿不准时保留记录'
        a.append(Cue(i,title,text,f'慢放 ×{speed:.2f}' if speed<.96 else '原速',n,str(SRC),round(t0*30),round(t1*30),30,focus,tap,r,(202,104,2356,1198),(),cam,tone,state=state,contiguous=i!='D01'))
    return Check('01D','弹窗是谁发的？','SoftCnKiller 扫描与弹窗定位',a,[
      ('a',0,0,'窗口没署名','以 VLC 为例',0,'source'),
      ('b',1,0,'拖动准星','松手的位置很重要',0,'P17'),
      ('c',2,0,'核对路径','认出软件名',0,'P18'),
      ('d',3,-.5,'网站通知','看清网址再设置',1,'site'),
      ('e',3,.5,'应用弹窗','先确认软件用途',0,'endcheck'),
      ('f',4,0,'还想复查？','按需查看扫描结果',2,'rule')],
      [('a','b'),('b','c'),('c','d'),('c','e'),('d','f'),('e','f')],
      '看见窗口，先查它属于哪个软件。右下角写着网址的通知，可以按网站分别管理。',('找到来源再处理','网站通知按网址管理，应用弹窗先查软件名。没有异常就不用额外扫描。',('01A','确认工具不需要了','正常卸载'),('01B','想更换安全软件','检查实时防护')),enter=14.0)
if __name__=='__main__':
    p=build();p.audit();p.render(sys.argv[1:] or None)
