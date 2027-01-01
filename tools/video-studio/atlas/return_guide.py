"""Returning player tutorials. Install after trail_plan, before select(key).

Use as the first branch of Trail.draw: if return_guide.draw(...): return.
Any shot without a listed take keeps its existing animated diagram.
"""
from return_guide_copy import COPY
from return_guide_cues import CUES
from return_guide_reels import T, choose

def install():
    """Apply copy to the existing registry, retaining sequence numbers and cue durations."""
    from review_script import SHOTS
    from trail_plan import FILMS
    for key, entries in COPY.items():
        SHOTS.setdefault(key,{}).update(entries)
    f=FILMS['10B']
    f.premise=f.spec.premise='换了实例才需要导入。先找旧资料，在新游戏里打开「数据迁移」。两份游戏都先保留。'
    for k,link in (('10B','核对游戏版本'),('10C','原实例自动更新')):
        f=FILMS[k]
        f.links=[('10',link) if key=='07' else (key,label) for key,label in f.links]
        f.spec.links='|'.join(key+' '+label for key,label in f.links)
    f=FILMS['10']
    f.spec.end='已经绑定，更新完成后用原账号直接进服'

def _companion(c,entry,j,total,t,age,duration):
    from log_cards import small
    from review_motion import progress
    from route_motion import soft,ss,box,centered,line,alpha,DEEP,OCEAN,SEA,BAY,FOG,ALERT,white
    import folio as mat
    tag,title,feature,note,branch,outcome=entry
    warning=tag.startswith('!')
    tag=tag.lstrip('!')
    col=ALERT if warning else SEA
    mid=1616
    q=soft(age,0,.40)
    u=soft(age,.04,.47)
    z=soft(age,.11,.45)
    y=137+11*(1-soft(t,0,.55))
    mat.card(c,1368,y,497,422,31,white,1,1.05)
    box(c,1471,y+32,290,55,23,mat.pair(col,white,.899))
    centered(c,tag,mid,y+59,31,col,'Bold',265,.81+.19*q)
    centered(c,title,mid,y+150+10*(1-q),53,DEEP,'Bold',435,.66+.34*q)
    centered(c,feature,mid,y+231+8*(1-u),41,col,'Bold',439,.70+.30*u)
    line(c,(1407,y+283),(1826,y+283),alpha(FOG,.68),2)
    small(c,note,mid,y+349+7*(1-z),424,34,OCEAN,.76+.24*z)
    y=590+17*(1-soft(t,.05,.6))
    mat.card(c,1368,y,497,284,30,white,1,1)
    opposite=ALERT if warning else BAY
    centered(c,branch,mid,y+71+6*(1-u),39,opposite,'Bold',443,.79+.21*u)
    small(c,outcome,mid,y+150+9*(1-z),429,37,DEEP,.71+.29*z)
    # No extra moving fraction under the update dialog. This strip counts
    # caption cards; one segment advances per message, not per game file.
    gap=10; width=(397-(total-1)*gap)/total
    for k in range(total):
        show=1 if k<j else ss(age,0,.58) if j==k else 0
        progress(c,1417+k*(width+gap),y+233,width,show,opposite,1,8)

def _stamp(c,i,label,t):
    from route_motion import white,tx,line,BAY,SEA,DEEP,OCEAN,soft
    import folio as mat
    y=22-6*(1-soft(t,0,.41))
    mat.card(c,54,y,1811,89,24,white,1,.93)
    tx(c,i.episode,85,y+60,42,BAY,'Bold','l',115)
    line(c,(217,y+22),(217,y+69),0xffb9d8e1,3)
    tx(c,'老玩家',246,y+59,37,OCEAN,'Medium')
    tx(c,i.heading,415,y+60,42,DEEP,'Bold','l',693)
    # The 10B secondary credit is composited later by the assembly pass.
    # It lives in x=1328..1612; keep that strip clear on this entire route.
    if i.episode=='10B':
        tx(c,label,1296,y+58,32,SEA,'Medium','r',386)
    else:
        tx(c,label,1825,y+59,36,SEA,'Medium','r',636)

def _recovery_paths(c,t):
    """A labelled decision tree uses only empty blue space in the guest still.

    Never put a guessed Restore button in recorded Windows UI. These are
    explanatory cards, with no cursor, menu chrome, or fabricated outcomes.
    """
    from route_motion import ss,soft,mix,alpha,white,DEEP,BAY,SEA,ALERT,FOG,tx,dot,box,line
    import folio as mat
    k=soft(t,1.5,.85)
    if k<.001:return
    left=579+44*(1-k)
    top=201+18*(1-k)
    mat.card(c,left,top,705,587,35,white,k,1.16)
    tx(c,'回收站里的两种处理方式',left+43,top+74,39,DEEP,'Bold','l',471,k)
    tx(c,'示意',left+660,top+74,32,BAY,'Bold','r',121,k)
    line(c,(left+45,top+111),(left+664,top+111),alpha(FOG,.69*k),2,ss(t,1.91,.68))
    second=ss(t,9.92,.87)
    for j,(heading,action,result,color) in enumerate((
            ('误删了文件','右键选「还原」','到原来的位置核对文件',BAY),
            ('确定是多余的安装包','只选中那一份，再删除','这样才真正腾出空间',ALERT))):
        p=soft(t,2.13+j*.55,.75)
        if p<.001:continue
        emphasis=second if j else 1-second
        op=p*(.61+.39*emphasis)
        x=left+120-7*emphasis
        y=top+138+211*j+14*(1-p)
        if j:
            line(c,(left+65,top+233),(left+65,y+89),alpha(FOG,p),6,ss(t,2.5,.82))
        dot(c,left+65,y+89,18+4*emphasis,white,color,5,p)
        dot(c,left+65,y+89,10,alpha(color,p*emphasis))
        box(c,x,y,542+14*emphasis,183,23,alpha(mat.pair(color,white,.913),op))
        tx(c,heading,x+22,y+46,31,color,'Bold','l',511,op)
        tx(c,action,x+22,y+105,40,DEEP,'Bold','l',511,op)
        tx(c,result,x+22,y+152,31,DEEP,'Medium','l',511,op)

def draw(pl,b,c,fr):
    i=pl.i
    episode=getattr(i,'episode','')
    if episode not in COPY or (i.ch,i.index) not in COPY[episode] or i.index not in T:
        return False
    from log_cards import closed,VIEW
    from route_motion import rc,white,SEA
    from follow_real import lens
    import folio as mat
    from director import subtitle
    from cinema import where
    t=fr/60
    j,age,d=where(i,fr)
    track=choose(T[i.index],t)
    image=track.read(pl,t)
    frame=track.pose(t)
    c.clear(white)
    c.save()
    try:
        mat.bed(c,i.ch,t+2.)
        x,y,w,h=VIEW
        mat.card(c,x-9,y-9,w+18,h+18,28,white,1,1.12)
        c.save()
        try:
            # The title begins only seven source pixels from the left border.
            # Inset the whole take to keep the stroke outside the M, even on a
            # wide camera move. Do not change scale partway through an action.
            screen=VIEW
            if track.name in ('rimport01','rlive-confirm01'):
                screen=(x+13,y+13*9/16,w-26,h-26*9/16)
            rc(c,x,y,w,h,20)
            remap=lens(c,image,frame,screen,track.crop)
            for a,z,rect,*tone in track.frames:
                if a<=t<=z:
                    closed(c,remap(*rect),t,a,z,tone[0] if tone else SEA)
            if i.index==36:_recovery_paths(c,t)
        finally:
            c.restore()
        _stamp(c,i,track.label,t)
        _companion(c,CUES[i.index][j],j,len(i.sub),t,age,d)
    finally:
        c.restore()
    subtitle(c,i,fr,False)
    return True
