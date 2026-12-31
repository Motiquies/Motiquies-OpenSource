"""Project every lesson back into the real desk at the end of the opening shot."""

from titles import *
from caption import cue_card
from choreography import arrive, glide, words
import space as st

DETAIL = {
    1: "surround/testing.png",
    2: "surround/neo4.png",
    3: "surround/versions.png",
    4: "surround/hmplayhome.png",
    5: "surround/pzh3.png",
    6: None,
    7: "surround/neo4.png",
    8: None,
    9: "stills/shot-10-01.png",
    10: "surround/testing.png",
    11: "surround/two-files.png",
    12: "surround/retry14.png",
    13: None,
    14: "../../win-safety/class-afterboth.png",
    15: "../../win-safety/review-labretry.png",
}


@lru_cache(2)
def maptophone(cam):
    m = st.quadmap(st.screenrect(st.cellpose(1, 1)), list(cam))
    return [tuple(m.mapXY(*z)) for z in st.DESK]


def look(c, film, movie, t, L, back):
    # When we pass the rim of the glass, the corners of the native picture fill the frame.
    phone = film.no == 6
    a = herm((t - 0.03) / 1.31) if not back else 1
    b = herm((t - L + 1.38) / 1.375) if not back else (1 - herm(t / 1.19))
    init = st.deskview(76, 226, 680, 0.008)
    pos = st.interpolate(a, st.DESK, init)
    turn = lift = 0
    dest = st.rect()
    if phone:
        r = gate(t, 0.99, 2.7) if not back else 1
        turn = herm((t - 0.85) / 1.52) if not back else 1
        lift = gate(t, 0.74, 1.8) if not back else 1
        target = st.deskview(164, 302, 711, 0.007)
        # Project the phone without changing its aspect ratio.
        pos = st.interpolate(r, pos, maptophone(tuple(target)))
        dest = maptophone(tuple(st.rect()))
    pos = st.interpolate(b, pos, dest)
    frame = movie((movie.n - 2) * (t / L if not back else (0.45 + 0.55 * t / L)))
    img = DETAIL[film.no]
    # Both displays carry real captures, with no drawn UI or clipped 16:9 content.
    android = "stills/shot-06-28.png" if phone else None
    st.world(
        c,
        img or frame,
        frame,
        pos,
        turn,
        lift,
        android,
        fixed=(b <= 0 and a >= 1 and turn in (0, 1) and not (phone and r < 1)),
    )
    return b


def mast(c, film, t, u, theme, back):
    card = arrive(t, 0.01, 0.59)
    x = 63 - 295 * u - 17 * (1 - card)
    w = 910
    q = card * (1 - u)
    y = 38 - 80 * u - 16 * (1 - card)
    if q < 0.001:
        return
    mat.card(c, x, y, w, 154, 31, white, q, 1.27)
    mark(c, x + 33, y + 27, 219, t - 0.02, q, 0.81)
    badge = arrive(t, 0.16, 0.48)
    interval_label(c, film.no, theme, x + 731 + 14 * (1 - badge), y + 23, q * badge, 34)
    words(
        c,
        tx,
        t,
        "入门指南",
        x + 281,
        y + 69,
        37,
        theme,
        "Medium",
        "l",
        290,
        op=q,
        wait=0.10,
        dx=-8,
        lift=8,
    )
    hand(c, film.title, x + 33, y + 130, 54, (t - 0.25) / 0.82, w - 75, mat.deep, "l", q, "Bold")


def opening(c, film, fr, movie):
    t = fr / 60
    L = film.intro / 60
    theme = mat.accents[film.color]
    b = look(c, film, movie, t, L, False)
    m = glide((t - L + 1.71) / 0.88)
    if m > 0.999:
        return
    c.save()
    if m > 0.001:
        c.saveLayerAlpha(None, round(255 * (1 - m)))
    mast(c, film, t, m, theme, False)
    c.save()
    c.translate((m**2) * 920, 0)
    index_panel(c, film, t - 0.19, L)
    c.restore()
    d = 1.98 if film.no == 6 else 1.17
    # Arc runs strictly through the gap above the phone.
    if m < 0.001:
        if film.no == 6:
            st.connector(c, (965, 479), (1020, 410), t, theme, d + 0.7)
        else:
            st.connector(c, (769, 382), (1021, 322), t, theme, d)
    if m > 0.001:
        c.restore()
    c.restore()
    from care import marked

    urgent = bool(marked(film.premise))
    cue_card(c, film.premise, t if urgent else t - 0.92, L - t - (0.44 if urgent else 1.37))


def closing(c, film, fr, movie):
    t = fr / 60
    L = film.ends / 60
    th = mat.accents[film.color]
    b = look(c, film, movie, t, L, True)
    a = gate(t, 0.46, 1.37)
    mast(c, film, t - 0.41, 1 - a, th, True)
    x = 1020 + 195 * (1 - a)
    y = 157 + 75 * (1 - a)
    w = 837
    h = 607
    if a > 0.003:
        mat.card(c, x, y, w, h, 36, white, a, 1.45)
        tx(c, "接下来", x + 48, y + 92, 51, th, "Bold", "l", 500, a)
        signal(c, x + 48, y + 136, w - 96, th, t - 0.67)
        hand(c, film.step, x + 48, y + 236, 53, (t - 1.05) / 1.22, w - 96, mat.deep, "l", a, "Bold")
        p = gate(t, 1.49, 2.11)
        cy = y + 323 + (1 - p) * 20
        interval_label(c, film.nextid, th, x + 47, cy - 35, p, 36)
        tx(c, T[film.nextid].title, x + 213, cy + 18, 47, mat.deep, "Medium", "l", w - 259, p)
        u = gate(t, 2.04, 2.83)
        if u:
            line(c, (x + 48, y + 410), (x + w - 48, y + 410), alpha(0xFFD6E7ED, u), 2.5, u)
            tx(c, "图文教程", x + 48, y + 487, 36, mat.slate, "Medium", "l", 357, u)
            tx(c, "motiquies.yuchan.moe", x + 48, y + 561, 49, th, "Bold", "l", w - 92, u)
    if film.no == 6:
        st.connector(c, (961, 512), (1020, 475), t, th, 1.32)
    else:
        st.connector(c, (769, 380), (1020, 482), t, th, 1.25)
    txt = end_text(film)
    a = gate(t, 1.24, 1.75)
    if a:
        pic(c, band(txt), 0, 855 + (1 - a) * 11, 1920, 225, a)


def end_text(film):
    if film.no == 13:
        txt = "把日志和操作步骤一起交给管理员。谢谢你，我们在海滨见。"
    else:
        txt = film.lead + "。" if not film.lead.endswith("。") else film.lead
        txt = {
            1: "能找到并解压文件，就可以试着安装游戏了。",
            2: "下次启动时，回到刚才解压出来的文件夹。",
            3: "启动时，请选刚刚导入的 Motiquies 实例。",
            4: "用 HMCL 选中刚刚安装的实例，再启动游戏。",
            5: "在 Prism 里，双击新建的实例就可以再次启动。",
            6: "下次打开 Zalith，记得选中今天装好的实例。",
            7: "以后用同一个玩家名重新进入，才能接着玩。",
            8: "需要时再回来查快捷键，也可以在游戏里查看按键设置。",
            9: "如果还是卡顿，记下地点和刚才做过的操作。",
            10: "等新实例能进服、个人资料也都在，再考虑清理旧实例。",
            11: "遇到无法判断的提示，先停下来，保留截图再询问。",
            12: "记住出问题前做的最后一步，方便说明情况。",
        }[film.no]
    return txt
