"""Edit the 3.5.2 Simple Voice Chat recordings into the 08 guide. No camera capture or microphone."""
from pathlib import Path
from copy import copy
from bisect import bisect_right
import os, json, shutil, time, tempfile, argparse
import atlas_episode as episode
from atlas_edit import Plan, Cut
from atlas_links import Span, movie
from atlas_stage import surface, writer, duration, start, root, out, shot, cutfile, run
from atlas_music import remix
from shore import Rush
from pen import white,sk,alpha,box,line,dot,pic
from choreography import group, arrive, glide
from review_motion import JADE, OCEAN, PLUM, WARM, TEXT, DEEP, mat, write, label, paper, progress, slide_title
from pc_guide_scenes import move, focus, zoom
from follow_real import lens
from caption import cue_card
import trail_mix as tm
import cv2, numpy as np

HERE=Path(__file__).resolve().parent
CAP=Path(os.environ.get('MQ_VOICE_SOURCE', 'local-voice-input')).resolve()
ORIGINAL=root()/'08'
WORK=HERE/'work/card-film/08'
def preview_environment():
    if any((p/'.git').exists() for p in (HERE, *HERE.parents)):
        raise SystemExit('Run this from an external studio workspace. No video output inside Git.')
    if not os.environ.get('MQ_VOICE_SOURCE'): raise ValueError('Supply the original recordings via MQ_VOICE_SOURCE')
    os.environ['RET']=str(HERE/'work')
    os.environ['ROUTE']=str(HERE/'preview')
    require(WORK==root()/'08', 'Output path mismatch')
BUILD=WORK/'assembly'
F=start('08')
SOURCES=[CAP/'lab03/edits/08-voice-352-zh-native.mp4']+[CAP/f'branch/lab04/shot-0{j}/08-voice-352-option-0{j}.mp4' for j in (1,2,3)]
PIN=['354f38fd9bb754bf834fdf513c46bf5e96c0c2ff54ae7a502dbb235233c00c1a','ae5b068c3a1021cdce6b50aa5c989bd61fa90b8845c746af374a100844e0c684','fe05b42f8b6f1d9ebc74703f7addf98df597e04fa7766b12289e47966beabaa0','05da6cf27a599e09209d7394e7400d22a8450cb89228a321d072bf8fb8d3c57d']
# All camera positions and labels use source frame numbers. Headless runs do not open
# a microphone. Separate launches of the menu are shown as separate demonstrations.
FCOUNT=[3135,704,1141,147]
GAP=102
HEAD=3150
OFF=[0,HEAD+GAP,HEAD+GAP*2+704,HEAD+GAP*3+704+1141]
END=OFF[-1]+147+68
START=10669
EXTRA=END-HEAD
W=(960,540,1790)
M=(951,545,879)
SET=(960,526,1260)
MIC=(821,570,620)
MENU=(960,534,974)
TV=(66,151,1192,686)
BAR=1579
KEYS={0:('按 V 打开语音菜单','3.5.2 · 语音实拍'),
      1:('按键通话和音量触发有什么不同','可选 · 更换通话方式'),
      2:('看清麦克风上有没有斜线','可选 · 取消和恢复静音'),
      3:('切回按键通话','恢复按住 F1 说话')}
# frame, step, source rectangle, right heading, action, additional detail, bottom cue
CUES=[
 (0,0,(972,960,468,60),'要不要开语音？','要说话，点「继续」','只打字，点「取消」','进游戏后按 V。只想打字，点「取消」即可。'),
 (277,0,(645,132,211,78),'先选输出','耳机或音箱','不确定就保留系统默认','选听声音的设备，然后点「继续」。'),
 (471,0,(645,132,211,78),'再选输入','麦克风','选好后点「继续」','选说话用的麦克风，再点「继续」。'),
 (669,1,(480,876,468,60),'想说话时再开麦','选左边的「按键通话」','松手就停止发送','推荐先用「按键通话」。右边的「音量触发」可能把身边的声音也传出去。'),
 (1007,1,(600,669,720,60),'记住你的通话键','默认按住 F1 说话','松开 F1 就停','记住这里的通话键。本例是 F1，点「继续」。'),
 (1273,1,(792,196,337,50),'平时只记两个键','V 打开语音菜单','F1 按住说话','这页会写出你的两个按键。在完成页按 V，就能看到语音菜单。'),
 (1614,2,(684,576,60,60),'这个按钮点不了？','按键通话时不可点','直接按住通话键即可','按键通话时麦克风按钮点不了，这是正常的。'),
 (1880,2,(684,489,225,60),'换耳机或麦克风','先点「设置」','再看输入和输出','点左上方的「设置」。'),
 (2012,2,(618,522,684,60),'按住哪个键？','看「按键通话」这一行','这里显示 F1','按住这里的键说话。没反应？检查系统麦克风权限。'),
 (2320,2,(618,711,339,60),'别人听不到我','左下角选输入设备','找到在用的麦克风','点左下角选输入设备。'),
 (2461,2,(645,165,211,78),'麦克风是输入','按设备名称挑选','选好后点「返回」','选好麦克风，再点「返回」。'),
 (2641,2,(963,711,339,60),'我听不到别人','右下角选输出设备','找到在用的耳机或音箱','听不到别人？点右下角选输出。'),
 (2806,2,(645,165,211,78),'耳机是输出','选好后点「返回」','回到设置再按 Esc 关闭','选好耳机，再点下方的「返回」。'),
 (2990,2,(963,711,339,60),'找不到设备？','先检查耳机插头','或确认蓝牙设备已连接','没有可选的设备？先检查连接。'),
 (HEAD,3,None,'按键通话就够用？','可以继续用 F1','下面演示另一种选择','按 Esc 退出。'),
 (OFF[1]+5,3,(684,489,225,60),'不用一直按键','从「设置」进去','音量触发是可选项','按 V 重新打开，点「设置」。'),
 (OFF[1]+179,3,(681,459,621,60),'切换通话方式','点「通话方式」这一行','先看当前模式','点一下「通话方式」，把按键通话改成音量触发。'),
 (OFF[1]+434,3,(681,459,621,60),'已经是音量触发','声音够响就会发送','周围人的声音也可能传出','用音量触发前先确认周围适合开麦。按 Esc 退出，再按 V 打开菜单。'),
 (OFF[2],3,(684,576,60,60),'先看麦克风','有斜线，当前静音','点一次取消静音','麦克风有红斜线，说明已静音。点一下它。'),
 (OFF[2]+247,3,(684,576,60,60),'斜线消失了','提示写的是下一步','现在可以点它静音','没有斜线，表示已取消静音。再点一次就静音。'),
 (OFF[2]+493,3,(684,576,60,60),'斜线回来了','现在已静音','点「设置」可切回去','斜线又出现了。再点「设置」。'),
 (OFF[2]+699,3,(681,459,621,60),'换回按键通话','再点「通话方式」','看下方是否显示通话键','再点「通话方式」，切回按键通话。'),
 (OFF[2]+972,3,(618,522,684,60),'又是按键通话了','按住 F1 说话','松开后停止发送','按 Esc 退出，再按 V 看看麦克风按钮。'),
 (OFF[3],3,(684,576,60,60),'已经切回来了','菜单用 V','说话按住 F1','这样就能按住 F1 说话，松开就停。')
]
# The real recording changes view just after each callback. An outline must never
# survive the transition, even when the new screen has a control in the same place.
HITS=[
 (0,92,274,(972,960,468,60)),(0,290,397,(636,123,660,96)),(0,408,471,(972,960,468,60)),
 (0,477,580,(636,123,660,96)),(0,588,666,(972,960,468,60)),
 (0,700,1005,(480,876,468,60)),(0,1017,1175,(600,669,720,60)),(0,1188,1272,(972,960,468,60)),
 (0,1317,1537,(746,190,428,116)),(0,1630,1757,(684,576,60,60)),(0,1871,2011,(684,489,225,60)),
 (0,2050,2350,(618,522,684,60)),(0,2382,2459,(618,711,339,60)),
 (0,2473,2565,(636,156,660,96)),(0,2571,2638,(633,861,666,60)),(0,2675,2802,(963,711,339,60)),
 (0,2816,2903,(636,156,660,96)),(0,2909,2974,(633,861,666,60)),
 (1,24,176,(684,489,225,60)),(1,231,428,(681,459,621,60)),(1,468,672,(681,459,621,60)),
 (2,15,239,(684,576,60,60)),(2,281,483,(684,576,60,60)),(2,517,586,(684,576,60,60)),
 (2,590,670,(684,489,225,60)),(2,723,934,(681,459,621,60)),(2,990,1103,(618,522,684,60)),
 (3,9,197,(684,576,60,60))]
CAM=[[(0,W),(1,W),(2.5,(1041,851,1255)),(4.18,(1041,851,1255)),(4.73,W),
      (11.5,W),(13.62,(941,750,1406)),(14.99,(941,750,1406)),(15.9,(815,947,994)),(16.67,(815,947,994)),
      (17.52,(951,771,1260)),(20.6,(951,771,1260)),(21.18,W),(22.6,(957,305,1233)),(25.4,(957,305,1233)),(26.8,MENU),
      (27.6,MENU),(29.15,(914,566,829)),(31.25,(911,568,830)),(32.57,(819,548,780)),(33.36,(874,552,917)),
      (34.15,SET),(35.66,(956,540,935)),(38.45,(956,540,935)),(40.48,(908,661,981)),(40.85,(931,592,1340)),
      (41.39,(955,540,1625)),(43.86,(955,540,1625)),(45,(1013,646,1039)),(46.56,(960,540,1482)),
      (47.3,(960,540,1625)),(49.51,(960,540,1625)),(50.2,SET)],
     [(0,MENU),(1.64,(859,527,794)),(2.66,(859,527,794)),(3.63,SET),(5.5,(961,479,896)),(10,(961,479,896)),(11.65,SET)],
     [(0,MENU),(1.8,MIC),(9.11,MIC),(10.7,MENU),(12,SET),(13.55,(961,510,929)),(18.9,(961,510,929))],
     [(0,MENU),(1.28,(847,571,686))]]

def require(ok, msg):
    if not ok: raise ValueError(msg)
def check_sources():
    require(ORIGINAL.resolve()!=WORK.resolve(), 'No write to published 08')
    for j,path in enumerate(SOURCES):
        require(tm.digest(path)==PIN[j] and duration(path)==FCOUNT[j],path.name)
    for j in range(len(CUES)-1):require(CUES[j+1][0]-CUES[j][0]>=90,'short cue')
def clock(frame):
    q=bisect_right(OFF,frame)-1
    tick=frame-OFF[q]
    return q,min(FCOUNT[q]-1,tick),max(0,tick-FCOUNT[q]+1)
def markers():
    # Button callback frames measured in each separate take.
    frame_ids=((273,470,665,1006,1272,1610,2011,2460,2639,2804,2977,3134),
               (176,431,703),(241,488,672,939,1140),())
    key_frames=({1610,3134},{703},{1140},set())
    for n,ticks in enumerate(frame_ids):
        for tick in ticks:
            require(0<=tick<FCOUNT[n], 'Invalid input frame')
            yield (OFF[n]+tick, 'key' if tick in key_frames[n] else 'tap', .061)
        if n:yield (OFF[n]-9, 'brush', .041)
def transcript():
    for k,(stamp,_,_,_,_,_,words) in enumerate(CUES):
        end=CUES[k+1][0] if k+1<len(CUES) else END
        yield (stamp+(1 if k else 11),end-1,words)
def stageplan():
    p=Plan(F)
    require(p.starts[10]==START and p.starts[11]==START+2010 and p.starts[12]==START+HEAD+156,'08 base has changed')
    change=START+HEAD
    shift=lambda m:m+(EXTRA if m>=change else 0)
    p.subs=[(shift(a),shift(b),t) for a,b,t in p.subs if not START<=a<change]
    p.subs=sorted(p.subs+[(START+a,START+b,t) for a,b,t in transcript()])
    p.labels=[(shift(t),label) for t,label in p.labels if not START<=t<change]
    p.labels=sorted(p.labels+[(START+t,name) for t,name in [(0,'按 V 打开语音菜单'),(669,'选择按键通话'),(1614,'设置和静音按钮'),(2012,'听不到或说不了'),(HEAD,'可选 · 音量触发'),(OFF[2],'识别麦克风上的斜线'),(OFF[2]+699,'恢复按键通话')]])
    p.starts={j:shift(t) for j,t in p.starts.items()}
    p.windows=[(shift(a),shift(b)) for a,b in p.windows]
    for ev in p.events:ev.begin=shift(ev.begin)
    p.extra=Cut(change,EXTRA,'origins',11)
    p.events=sorted([*p.events,p.extra],key=lambda e:e.begin)
    p.total+=EXTRA;p.finish+=EXTRA;p.start_extra=change;p.lesson_extra=EXTRA
    p.stops=p.book.art(p.starts)
    p.check()
    return p

def indicator(c,frame,age,rect,img,text,movebox):
    tab,col,top,note,sub=text
    tone=[OCEAN,JADE,OCEAN,PLUM][tab]
    k=arrive(frame/60,0,.51)
    group(c,k,42,17,anchor=(BAR,465),scale=.024)
    paper(c,1296,141,570,706,1,white,29)
    # Single active station throughout a continuous take.
    points=[1369,1510,1651,1792]
    highlights=min(3,max(0,tab))
    line(c,(points[0],212),(points[-1],212),0xffd5e3e7,6)
    position=points[tab]
    step=next(a for a,b,*_ in CUES if b==tab)
    if tab:position=points[tab-1]+141*glide((frame-step)/31)
    line(c,(points[0],212),(position,212),tone,6)
    for j,name in enumerate(('设备','按键','通话','静音')):
        bright=j==highlights
        dot(c,points[j],212,10,tone if j<=highlights else 0xffb1c7d0)
        write(c,name,points[j],272,32,tone if bright else TEXT,'Bold' if bright else 'Medium',123,1,'c')
    dot(c,position,212,19,alpha(tone,.20))
    dot(c,position,212,11,tone)
    enter=arrive(age,.0,.30)
    group(c,enter,0,20,anchor=(BAR,545),scale=.026)
    write(c,top,BAR,380,47,DEEP,'Bold',513,1,'c')
    # Real GUI pixels copied from the active frame, never a simulated control.
    if col is not None and rect:
        x,y,w,h=rect
        rx,ry,rw,rh=movebox(*rect)
        factor=min(470/w,158/h)
        ww,hh=w*factor,h*factor
        dest=(BAR-ww*.5,531-hh*.5,ww,hh)
        q0=glide(age/.45)
        here=zoom((rx,ry,rw,rh),dest,q0) if rx>TV[0]-2 and ry>=TV[1] and ry+rh<=TV[1]+TV[3] and rx+rw<=TV[0]+TV[2] else dest
        ax,ay,aw,ah=here
        ay-=4*q0*(1-q0)*30
        visibility=glide((age-.06)/.24)
        if visibility>.001:
            box(c,ax-6,ay-6,aw+12,ah+12,11,alpha(white,visibility),alpha(tone,.7*visibility),4)
            pic(c,img,ax,ay,aw,ah,visibility,src=rect)
    elif rect is None:
        label(c,'语音 · 可继续用 F1',BAR,529,449,tone,1,38)
    a=arrive(age,.13,.36)
    write(c,note,BAR,702+12*(1-a),39,tone,'Bold',506,a,'c')
    write(c,sub,BAR,773+14*(1-a),32,TEXT,'Medium',512,a,'c')
    c.restore()
    c.restore()
def compose(canvas,img,frame):
    c=canvas;q,src,tail=clock(frame)
    step=bisect_right([r[0] for r in CUES],frame)-1
    begin,tab,rc,headline,act,note,caption=CUES[step]
    age=(frame-begin)/60
    stop=CUES[step+1][0] if step+1<len(CUES) else END
    fr=frame/60
    i=copy(BASE_SHOTS[0 if frame<2010 else 1])
    i.heading=KEYS[q][0] if q else ('按 V 打开语音菜单' if frame<2012 else '听不到或说不了')
    i.heading='通话方式和静音' if frame>=HEAD and not q else i.heading
    c.clear(white)
    slide_title(c,i,fr,KEYS[q][1] if frame<HEAD or q else '可选 · 通话方式')
    x,y,w,h=TV
    is_gap=(q<3 and OFF[q+1]-GAP<=frame<OFF[q+1])
    gap=glide((tail-3)/20)*glide((OFF[q+1]-frame)/17) if is_gap else 0
    view=(x+29*gap,y+18*gap,w-58*gap,h-36*gap)
    paper(c,view[0]-10,view[1]-10,view[2]+20,view[3]+20,1,white,29)
    cam=move(src/60,*CAM[q])
    c.save()
    c.clipRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(*view),19,19),True)
    pt=lens(c,img,cam,view)
    c.restore()
    for n,a,b,r in HITS:
        if n==q and a<src<b and not is_gap:
            focus(c,pt,r,src/60,a/60,b/60,(PLUM if q else JADE),slot=view)
    # Keep the real last frame on the left. An explicit intertitle covers the cue
    # area during gaps so the loss of the world behind it cannot be read as a keypress.
    # Stop the magnified copy before a page switch. Never magnify a different button.
    show=not (q==0 and ((274<=frame<278) or (468<=frame<473) or (662<=frame<672) or
                (1003<=frame<1010) or (1270<=frame<1275) or (1607<=frame<1619)
                or (2008<=frame<2016) or (2456<=frame<2465) or (2634<=frame<2644)
                or (2799<=frame<2811) or (2969<=frame<2990))) and not (q==1 and 174<=src<179 or q==2 and 669<=src<699 or q==2 and 938<=src<972)
    if is_gap:
        jt=(frame-OFF[q+1]+GAP)/60
        group(c,arrive(jt,0,.30),26,16,anchor=(BAR,487),scale=.017)
        paper(c,1296,141,570,706,1,white,29)
        label(c,'从设置页退出',BAR,283,442,OCEAN,1,36)
        write(c,'Esc',BAR,450,78,DEEP,'Bold',385,1,'c')
        line(c,(BAR,488),(BAR,579),JADE,6,glide(jt/.55))
        k=arrive(jt,.16,.42)
        dot(c,BAR,579,11,alpha(JADE,k))
        write(c,'再按 V',BAR,686,62,JADE,'Bold',456,k,'c')
        write(c,'重新打开语音菜单',BAR,767,34,TEXT,'Medium',484,k,'c')
        c.restore()
    else:
        indicator(c,frame,age,rc,img,(tab,rc if show else None,headline,act,note),pt)
    elapsed=frame-begin-(1 if step else 11)
    if elapsed>0:cue_card(c,caption,elapsed/60,(stop-frame)/60,False)

BASE_SHOTS=[shot(F,j) for j in (10,11)]
def frame_at(streams,t,b,c):
    q,j,_=clock(t)
    if q not in streams: streams[q]=Rush(SOURCES[q])
    compose(c,streams[q](j),t)
    return b
def sample(frames,tag,width,count):
    streams={};pics=[];b,s,c=surface()
    for t in frames:
        frame_at(streams,t,b,c)
        p=cv2.resize(b[:,:,:3],(width,round(width*9/16)),interpolation=cv2.INTER_AREA)
        p=cv2.copyMakeBorder(p,0,18,0,0,cv2.BORDER_CONSTANT)
        cv2.putText(p,'%s / %.1fs'%(t,t/60),(3,p.shape[0]-4),0,.42,(240,240,240),1,cv2.LINE_AA)
        pics.append(p)
    for v in streams.values():v.close()
    while len(pics)%count:pics.append(np.zeros_like(pics[0]))
    dest=HERE/(tag+'.jpg')
    ok,payload=cv2.imencode('.jpg',np.vstack([np.hstack(pics[i:i+count]) for i in range(0,len(pics),count)]),[1,93])
    require(ok,'Review render')
    dest.write_bytes(payload);print(dest)
def ordered_shots(p):
    return [(0,2010,cutfile(F,10)),(2010,HEAD,cutfile(F,11)),(HEAD,END,movie(BUILD,p.extra))]

def render_voice(p,redo=False):
    streams={}
    b,s,c=surface()
    BUILD.mkdir(exist_ok=True,parents=True)
    for i,j,dst in ordered_shots(p):
        if dst.is_file() and not redo:
            require(duration(dst)==j-i,'Wrong frame count for '+dst.name)
            continue
        work=dst.with_suffix('.working.mp4')
        require(not work.exists(),str(work)+' still present')
        w=writer(work,4,'16','veryfast'); t0=time.monotonic()
        try:
            for t in range(i,j):
                frame_at(streams,t,b,c)
                w.stdin.write(b.data)
                if (t-i+1)%600==0:print('VOICE',dst.name,t-i+1,j-i,round(time.monotonic()-t0,1),flush=True)
        finally:
            w.stdin.close();rc=w.wait()
        require(rc==0 and duration(work)==j-i,'Render incomplete')
        work.replace(dst)
        print('DONE',dst.name,j-i,flush=True)
    for s in streams.values():s.close()

def music(p,folder):
    # Existing music stays in its original order. Pause it on the optional
    # microphone detour, where only sounds for the real UI actions are heard.
    cut,sheet=remix(p)
    f=copy(p.f)
    f.length=p.total;f.finish=p.finish;f.prelude=0
    f.intimes={k:p.starts[j] for j,k in enumerate(f.path) if j not in (10,11)}
    f.points=[(t,'') for t in f.intimes.values()]
    f.insert_foley=[(START+tick,role,gain) for tick,role,gain in markers()]+[(START+1,'page',.046)]
    plan=dict(edition='3.5.2/08',frames=p.total,actions=list(f.intimes.values()),finish=p.finish,tracks=cut['cuts'][f.key],
              hashes=[cut['inputs'][k['id']]['sha256'] for k in cut['cuts'][f.key]], insert_foley=f.insert_foley)
    wavefile=folder/'music.m4a'
    with tempfile.TemporaryDirectory(dir=folder,prefix='audio-') as temp:
        temp=Path(temp)
        audio=tm.make_mix(f,cut,temp)
        tmp=temp/'music.m4a'
        run('-i',audio,'-map_metadata','-1','-map','0:a:0','-c:a','aac','-ar','48000','-b:a','192k',tmp)
        tmp.replace(wavefile)
    (folder/'mix.json').write_text(json.dumps({'plan':plan,'sha256':tm.digest(wavefile)},indent=2,ensure_ascii=False),'utf8')
    return wavefile,sheet

def prepare(p,redo):
    for j in range(len(F.path)):
        if j in (10,11):continue
        src=ORIGINAL/f'{j:02d}.mp4';dst=cutfile(F,j)
        require(duration(src)==shot(F,j).frames,'Bad source clip')
        if not dst.exists():shutil.copyfile(src,dst)
        require(tm.digest(dst)==tm.digest(src), 'Original source changed: '+src.name)
    # Let the route magnify the actual new recording. All changes are local
    # to this process and saved under the preview directory only.
    import atlas_links
    atlas_links.PICKS['08'][10]=(3,3.1)
    original=atlas_links.view
    def get_view(f,n,atend=False):
        return TV if f.key=='08' and n in (10,11) else original(f,n,atend)
    atlas_links.view=get_view
    focus_plan=copy(p)
    focus_plan.events=[e for e in p.events if e.kind!='origins']
    atlas_links.links(focus_plan,BUILD,force=redo)

def preview(p):
    final=out()/'分集'/F.file.name
    aud=BUILD/'music.m4a'
    from log_walk import meta,dump
    from types import SimpleNamespace
    dest=out()/'08-语音设置与静音按钮-3.5.2.mp4'
    labels=[(t-START,title) for t,title in p.labels if START<=t<START+END]
    subs=[(a-START,b-START,words) for a,b,words in p.subs if START<=a and b<START+END]
    sr=dest.with_suffix('.srt')
    dump(sr,subs)
    with tempfile.TemporaryDirectory(dir=BUILD,prefix='preview-') as tmp:
        temp=Path(tmp)
        points=temp/'markers.txt'
        meta(points,labels,END)
        file=WORK/'voice.ffconcat'
        lines=['ffconcat version 1.0']
        for i,j,dst in ordered_shots(p):
            lines.extend(["file '"+dst.relative_to(WORK).as_posix()+"'",f'duration {(j-i)/60:.10f}'])
        file.write_text('\n'.join(lines)+'\n','ascii',newline='\n')
        q=temp/'preview.mp4'
        run('-f','concat','-safe','1','-auto_convert','0','-i',file,'-i',aud,'-f','ffmetadata','-i',points,
            '-map','0:v:0','-map','1:a:0','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','192k',
            '-af',f'atrim=start_sample={START*800}:end_sample={(START+END)*800},asetpts=PTS-STARTPTS,afade=t=in:d=1.05,afade=t=out:st={END/60-.72:.4f}:d=0.69',
            '-movflags','+faststart',q)
        episode.verify(q,SimpleNamespace(labels=labels,total=END),True)
        q.replace(dest)
    print('VOICE REVIEW',dest,tm.digest(dest),flush=True)
    report={'episode':tm.digest(final),'excerpt':tm.digest(dest),'footage':PIN,'frameCounts':FCOUNT,
            'cutStartFrames':OFF,'totalFrames':END,'chapterCount':len(labels),'subtitleCount':len(subs),
            'maxCps':round(max(len(txt)*60/(b-a) for a,b,txt in subs),2),'noVoice':True,'worldJoined':False}
    (out()/'voice-qc.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--render',action='store_true')
    parser.add_argument('--all',action='store_true')
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--redo',action='store_true')
    args=parser.parse_args()
    preview_environment();check_sources();p=stageplan()
    require(all(len(words)*60/(b-a)<6.6 for a,b,words in transcript()),'Voice captions too fast')
    require(len(list(markers()))==23,'Action count mismatch')
    print('Verified four takes. Extra frames',EXTRA,'preview frames',END,'of',p.total,'in',WORK,flush=True)
    if args.render or args.all:
        render_voice(p,args.redo)
    if args.all:
        prepare(p,args.redo)
        p.notes(BUILD)
        episode.music=music
        episode.assemble(p,BUILD,True)
    if args.preview or args.all:preview(p)
