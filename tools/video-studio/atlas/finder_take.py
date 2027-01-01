"""A self-contained, shorter version of the VLC practice for people who know where the tool is."""
import field_cinema as film
from field_scan import Check
from field_locator import extend
from field_cinema import WORK,bookdir
def build():
    events=[]
    extend(events)
    ix=next(j for j,x in enumerate(events) if x.id=='P10')
    end=next(j for j,x in enumerate(events) if x.id=='site')
    seq=events[ix:end]
    seq[0].contiguous=False
    p=Check('01D-sample','用准星查弹窗来源','弹窗定位实拍',seq,[
      ('a',0,0,'辨认弹窗','以 VLC 为例',0,'P10'),
      ('b',1,0,'按住准星','拖进目标窗口',0,'P15'),
      ('c',2,-.5,'还是工具自己','露出目标再拖',2,'P16'),
      ('d',2,.5,'查到软件名','看路径最后一段',1,'P18'),
      ('e',3,0,'核对来源','认出发提示的软件',0,'compare')],
      [('a','b'),('b','c'),('b','d'),('c','e'),('d','e')],
      '弹窗是谁发的？以 VLC 的「关于」窗口为例，你只需查眼前的弹窗，不用安装 VLC。',
      ('认出来源再决定','常用软件可以关推广。不用的软件，从「设置 → 应用」正常卸载。',('01D','通知还是弹窗','分清来源'),('01A','确认不需要后','正常卸载')),enter=10)
    p.key='01D'
    p.folder=WORK/'standalone-locator'/'assembly'
    p.folder.mkdir(exist_ok=True,parents=True)
    return p

def deliver(p,parts=None):
    dest=bookdir()/'分镜样片'
    dest.mkdir(exist_ok=True,parents=True)
    original=film.bookdir
    try:
        film.bookdir=lambda:p.folder.parent
        p.render(parts)
    finally:film.bookdir=original
    for subdir,ext in [('分集','.mp4'),('分集字幕','.srt')]:
        f=p.folder.parent/subdir/(p.key+'-'+p.file+ext)
        if f.exists():f.replace(dest/f.name)
if __name__=='__main__':
    p=build()
    p.audit()
    deliver(p)
