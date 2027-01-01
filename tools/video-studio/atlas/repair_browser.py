"""01A. Source-timed browser recordings, with the same captions and clock.

Read-only. hires/ contains compositor frames from isolated offline sessions.
One record describes one browser action. A frame persists until the next
timestamp. The screen and its focus ring share a single source transform.
The operating-system file picker never appears in these recordings.
"""
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
import json
import os

from pen import R, sk, white, pic, alpha, box, line, dot, mix
from review_motion import (JADE, OCEAN, DEEP, TEXT, WARM, write, mat, paper,
                           legend, slide_title, where, arrive, glide, blend)

DESK = (92, 168, 1182, 504)
RATIO = DESK[2] / DESK[3]


def _base():
    return Path(os.environ['RET']).resolve()


@lru_cache(10)
def _take(base, name):
    root = base / 'pc-review' / 'browser' / 'hires'
    meta = json.loads((root / (name + '.json')).read_text(encoding='utf-8'))
    times, ids = zip(*meta['frames'])
    return root, times, ids, {action: rect for _,action,rect in meta['events']}


@lru_cache(5)
def _picture(path):
    # Keep only the current leg of the operation in memory.
    img = sk.Image.MakeFromEncoded(sk.Data.MakeWithCopy(path.read_bytes()))
    if img is None:
        raise ValueError(path)
    return img.makeRasterImage()


def _at(a, points, ease=False):
    """Retiming pins are linear. Only the lens eases between its stops."""
    if a <= points[0][0]:
        return points[0][1:]
    for prev, cur in zip(points, points[1:]):
        if a < cur[0]:
            u = (a-prev[0])/(cur[0]-prev[0])
            if ease:
                u = glide(u)
            return tuple(mix(x,y,u) for x,y in zip(prev[1:],cur[1:]))
    return points[-1][1:]


def _focus(a, *windows):
    for start, stop, rect in windows:
        if start <= a < stop:
            return rect, min(arrive(a, start, .32), glide((stop-a)/.18))
    return None, 0


def _glass(c, img, lens, mark, tint, scale=1, plate=None):
    from field_cinema import outline
    cx,cy,w = lens
    w = min(w, img.width()/scale, img.height()/scale*RATIO)
    h = w/RATIO
    x = min(max(0,cx-w/2),img.width()/scale-w)
    y = min(max(0,cy-h/2),img.height()/scale-h)
    X,Y,W,H = DESK
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(R(*DESK),21,21),True)
    pic(c,img,*DESK,src=(x*scale,y*scale,w*scale,h*scale))
    if plate is not None:
        from repair_canvas import adjust
        c.save()
        c.translate(X,Y)
        c.scale(W/w,H/h)
        c.translate(-x,-y)
        adjust(c,'repair-01-first',plate,'clean')
        c.restore()
    outline(c,DESK,(x,y,w,h),*mark,tint)
    c.restore()
    box(c,X,Y,W,H,21,None,0x25103142,2)


def _play(c, name, a, pins, lens, focus, tint=JADE):
    folder, times, ids, controls = _take(_base(),name)
    when, = _at(a,pins)
    image = _picture(folder/(ids[max(0,bisect_right(times,when)-1)]+'.png'))
    mark, k = _focus(a,*focus)
    if isinstance(mark,str):
        mark = controls[mark]
    _glass(c,image,_at(a,lens,True),(mark,k),tint,scale=2)


def _film(pl,c,filename,clock,lens,mark,tint=JADE,clean=False):
    rush = pl.vid(str(filename))
    frame = int(clock*rush.fps+.00001)
    _glass(c,rush(frame),lens,mark,tint,plate=frame if clean else None)


def _guide(c,a,area,steps,tone=JADE):
    """Place the current and following landmarks beside, never on, the UI."""
    x = 1330
    write(c,area,x,229,37,DEEP,'Bold',476,arrive(a,0,.36))
    line(c,(x,261),(1805,261),0xffdbe8e8,2)
    n = len(steps)
    top, gap = 330, (289/(n-1) if n > 1 else 0)
    u = sum(blend(a,t-.32,.52) for t,_,_ in steps[1:])
    A = x+15
    if n>1:
        line(c,(A,top),(A,top+gap*(n-1)),0xffdbe8e8,6)
        if u>.002:
            line(c,(A,top),(A,top+gap*u),tone,6)
    for index,(t,head,detail) in enumerate(steps):
        y = top+gap*index
        p = arrive(a,.04+.065*index,.46)
        h = max(0,1-abs(index-u))
        reached = glide(u+1-index)
        dot(c,A,y,13,alpha(mat.pair(0xffc4d9d8,tone,reached),p))
        dot(c,A,y,6,alpha(white,p))
        if h>.01:
            dot(c,A,y,23,alpha(tone,p*.14*h))
            dot(c,A,y,9,alpha(tone,p*h))
        ix = x+51+9*h
        write(c,head,ix,y-1+10*(1-p),34+4*h,mat.pair(TEXT,tone,h),'Bold',416,p)
        write(c,detail,ix,y+43+10*(1-p),29,DEEP,'Medium',417,p)
    return tone


def _note(c,a,lines,tone=JADE):
    k = max(0,bisect_right([row[0] for row in lines],a)-1)
    t,subject,detail = lines[k]
    legend(c,subject,detail,arrive(a,t,.38),tone)


def _manager(c,key,a,d):
    exporting = key=='export'
    # Search field -> right-hand Organize button -> actual hovered entry.
    menu = 3.23 if exporting else 3.09
    landing = 1.86 if exporting else 2.50
    hover = 2.735 if exporting else 3.36
    _play(c,key,a,[(0,0),(1.3,.68),(menu,landing),(menu+1.24,hover),(d,hover+1.1)],
          [(0,600,176,1200),(.95,600,176,1200),
           (menu-.62,1035,74,430),(menu-.08,1035,74,430),
           (menu+.60,988,127,609),(menu+1.16,988,127,609),
           (menu+2.37,1038,189,376),(d,1038,189,376)],
          [(.12,1.04,(13,9,108,39)),(menu-1.14,menu,'organize'),
           (menu+1.24,d,key)],JADE if exporting else OCEAN)

def _export(pl,c,a,d):
    cut = 2.4
    _guide(c,a,'换浏览器前',[
        (0,'旧浏览器','找到「收藏」或「书签」'),
        (cut,'Chrome 示例','按 Ctrl + Shift + O'),
        (cut+4.49,'导出书签','记住 .html 文件放在哪')])
    if a<cut:
        _film(pl,c,'../../take-reel/rmxbookmark.mp4',4.32+a,
              _at(a,[(0,118,49,241),(.47,118,49,241),(1.95,106,57,215)],True),
              _focus(a,(.27,cut,(8,76,65,22))))
    else:
        _manager(c,'export',a-cut,d-cut)
    _note(c,a,[(0,'360 浏览器','先找收藏入口。不同浏览器的菜单位置会有差别。'),
               (cut,'书签管理器','在 Chrome 里，点右上角竖着的三个点。'),
               (cut+4.49,'导出入口','选「导出书签」。保存时可取名为「收藏夹.html」。')])


def _test(c,a,d):
    # The cut to each plain text file is an observed navigation. Show the
    # browser's Back operation before opening the second link.
    _guide(c,a,'打开练习文件',[
        (0,'收藏夹.html','蓝色文字是可打开的链接'),
        (2.06,'点开，再返回','再试另一个常用网址'),
        (8.47,'另查登录方式','原浏览器先留着')],OCEAN)
    _play(c,'verify',a,
          [(0,0),(1.99,1.17),(2.06,1.20),(4.03,2.47),(6.14,3.66),(8.47,5.08),(d,6.03)],
          [(0,215,87,457),(.51,215,87,457),(1.74,132,116,300),
           (2.04,132,116,300),(2.66,155,83,364),(3.56,155,83,364),
           (4.02,166,91,416),(4.48,166,91,416),(5.7,142,126,314),
           (6.11,142,126,314),(6.71,157,81,366),(8.19,157,81,366),
           (8.59,170,94,430),(d,170,94,430)],
          [(.62,2.02,'first.open'),(2.64,3.98,(6,59,229,29)),
           (4.73,6.10,'second.open'),(6.68,8.36,(6,59,219,29)),
           (8.78,d,(5,113,104,47))],OCEAN)
    _note(c,a,[(0,'离线练习','这里用两个本地练习页，演示如何逐个核对书签。'),
               (4.03,'返回列表','用浏览器的返回键，或按 Alt + ←，再试第二条。'),
               (8.47,'先别卸载','能打开网页，不代表账号也能登录。书签文件不含密码。')],OCEAN)


def _import(c,a,d):
    cut = 2.15
    onward = d-3.01
    _guide(c,a,'换到新浏览器',[
        (0,'先找入口','Edge 叫「收藏夹」'),
        (cut,'Chrome 示例','选「导入书签」'),
        (onward,'用同一份文件','导入后再核对网址')],OCEAN)
    if a < cut:
        _play(c,'edge-list',a,[(0,0),(cut,2.25)],
              [(0,343,124,813),(.45,343,124,813),(1.74,197,95,428)],
              [(.35,cut,(42,26,121,38))],OCEAN)
    elif a < onward:
        _manager(c,'import',a-cut,onward-cut)
    else:
        t = a-onward
        _play(c,'edge-verify',t,[(0,0),(1.30,1.25),(3.01,2.53)],
              [(0,165,93,401),(.43,165,93,401),(1.22,148,115,333),
               (1.90,155,80,387)],[(.18,1.29,'open'),(1.88,3.01,(6,59,227,29))],OCEAN)
    _note(c,a,[(0,'名称不同','Edge 的「收藏夹」和 Chrome 的「书签」都用来保存网址。'),
               (cut,'书签管理器','在新的 Chrome 里按 Ctrl + Shift + O，再点右上角三个点。'),
               (cut+4.35,'导入入口','选「导入书签」，找到旧浏览器导出的 .html 文件。'),
               (onward,'Edge 练习','这里直接打开同一份练习文件，尚未把它导入收藏夹。')],OCEAN)


def _home(pl,c,a,d):
    cut = 2.75
    _guide(c,a,'从哪里打开',[
        (0,'点外部链接','由系统选择浏览器'),
        (cut,'自己启动浏览器','检查「起始页面」'),
        (cut+4.71,'按下主页按钮','检查「外观」')])
    if a < cut:
        _film(pl,c,'../../take-reel/rmxrepair.mp4',134.35+a,
              _at(a,[(0,600,854,455),(.39,600,854,455),(2.12,594,857,340)],True),
              _focus(a,(.32,cut,(466,824,209,91))))
    else:
        _play(c,'home',a-cut,[(0,0),(1.41,1.28),(2.02,1.54),(3.49,3.36),
                             (4.67,4.05),(5.16,4.41),(d-cut,6.09)],
              [(0,218,343,502),(1.25,218,343,502),(2.23,535,187,475),
               (3.43,535,187,475),(4.41,216,266,499),(4.68,216,266,499),
               (5.66,662,299,775),(d-cut,662,299,775)],
              [(.03,1.39,(14,386,182,36)),(2.18,3.48,(353,121,327,144)),
               (4.17,4.77,(14,266,156,36)),(5.52,d-cut,(345,278,657,45))])
    _note(c,a,[(0,'Windows 10','在「设置 → 应用 → 默认应用」里找「Web 浏览器」。'),
               (cut,'Chrome 设置','打开浏览器时出现哪一页，先看「起始页面」里选了哪项。'),
               (cut+4.58,'另一个入口','点击主页按钮才打开的页面，单独到「外观」里查。')])


def _apps(pl,c,t,d,from_top=True):
    # List recorded BEFORE cleanup, not the state after removing an extension.
    path = _base()/'takes'/'repair-01-first.mp4'
    if from_top:
        camera = _at(t,[(0,836,506,604),(.70,836,506,604),
                        (1.55,828,797,538),(d,828,797,538)],True)
        mark = _focus(t,(0,.79,(619,451,135,39)),(1.5,d,(619,703,218,169)))
    else:
        camera = _at(t,[(0,832,601,616),(.65,832,601,616),
                        (1.7,832,659,523)],True)
        mark = _focus(t,(.27,d,(622,580,291,42)))
    _film(pl,c,path,374.28+t,camera,mark,OCEAN,True)


def _extensions(pl,c,a,d):
    cut = 2.26
    onward = d-3.54
    _guide(c,a,'浏览时跳转',[
        (0,'Chrome 设置','点「扩展程序」'),
        (cut,'核对扩展名称','只移除确认不需要的'),
        (onward,'移除后又出现','回系统查同名程序')],OCEAN)
    if a < cut:
        _play(c,'extensions-start',a,[(0,0),(cut,1.73)],
              [(0,306,577,703),(.27,306,577,703),(1.68,193,662,412)],
              [(.31,cut,(13,659,159,39))],OCEAN)
    elif a < onward:
        t = a-cut
        _play(c,'extensions',t,[(0,0),(1.5,.71),(onward-cut,2.0)],
              [(0,289,103,626),(.47,289,103,626),(1.34,157,79,390),
               (2.29,157,79,390),(3.24,521,145,1138),(onward-cut,521,145,1138)],
              [(.28,2.29,(13,62,185,38))],OCEAN)
    else:
        _apps(pl,c,a-onward,d-onward)
    _note(c,a,[(0,'扩展程序','扩展能给浏览器添加功能，排查跳转时也要看这里。'),
               (cut,'空白示例','练习浏览器没有安装扩展。拿不准时，先记下名称和来源。'),
               (onward,'清理前实拍','「应用和功能」里按名称查找。仅凭名字不能确定跳转原因。')],OCEAN)


def _notices(pl,c,a,d):
    cut = d-2.43
    _guide(c,a,'看弹窗的来源',[
        (0,'显示网址','隐私与安全 → 网站设置'),
        (3.5,'点开「通知」','核对允许发送通知的网址'),
        (cut,'显示程序名','回应用列表查找')])
    if a<cut:
        _play(c,'notifications',a,[(0,0),(.94,.47),(1.36,1.05),(2.29,2.20),
                                   (3.51,2.85),(3.91,3.04),(4.71,3.87),
                                   (5.61,4.45),(6.01,4.8),(cut,7.09)],
              [(0,200,115,506),(.84,200,115,506),
               (1.59,575,348,1120),(2.35,604,644,618),
               (3.42,604,644,618),(4.24,657,548,760),
               (5.53,657,548,760),(6.23,659,617,761),
               (6.51,659,617,761),(7.64,557,663,536)],
              [(.03,.99,(13,145,186,37)),(2.27,3.64,(350,726,507,43)),
               (4.12,5.71,(350,519,648,57)),(6.32,cut,(350,673,287,94))])
    else:
        _apps(pl,c,a-cut,d-cut,False)
    _note(c,a,[(0,'Chrome 设置','看到网址，先按「隐私与安全 → 网站设置」找到权限。'),
               (3.69,'通知权限','在权限里找到「通知」，点这一行查看。'),
               (5.96,'按网址核对','这台练习机的允许列表为空。有记录时，核对完整网址。'),
               (cut,'清理前实拍','看不清就截完整提示。风险警告看 11，反馈前遮住个人信息。')])


def browser(pl,c,fr):
    """Six exact sections. The caller still owns the subtitle and clock."""
    item = pl.i
    j,a,d = where(item,fr)
    key = (item.index,j)
    if key not in ((28,3),(28,4),(34,2),(34,3),(34,4),(34,5)):
        return False
    slide_title(c,item,fr/60,'离线练习' if key==(28,4) else '实拍讲解')
    paper(c,70,145,1780,551,1,white,28)
    if key==(28,3): _export(pl,c,a,d)
    elif key==(28,4): _test(c,a,d)
    elif key==(34,2): _import(c,a,d)
    elif key==(34,3): _home(pl,c,a,d)
    elif key==(34,4): _extensions(pl,c,a,d)
    else: _notices(pl,c,a,d)
    return True
