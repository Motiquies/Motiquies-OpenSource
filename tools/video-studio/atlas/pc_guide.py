"""Desktop tutorial overlay, installed after trail_plan and before select(key)."""
from functools import wraps

from pc_guide_copy import LABELS, ROUTES


def install():
    import trail_plan
    import review_script
    import continuity as co
    if getattr(trail_plan, '_pc_guide_ready', False):
        return
    for episode, patches in ROUTES.items():
        review_script.SHOTS.setdefault(episode, {}).update(patches)

    # section() is also imported directly in other modules. Its look-up of
    # revise_item is late-bound, so leave section itself in place.
    before = trail_plan.revise_item

    @wraps(before)
    def revised(it):
        it = before(it)
        key = (it.ch, it.index)
        episode = getattr(it, 'episode', '')
        if episode in ROUTES and key in LABELS:
            it.keys = list(LABELS[key])
        return it

    trail_plan.revise_item = revised

    # This screen is shared by 02 and 02B. The old endpoint was frame 147
    # during the list transition. The list is readable at 5.1s. Keep rolling
    # for the whole cue after the same recorded button press at 4.54s.
    co.setv((4, 11, 0, 0), title='按钮下方是当前实例名', end=2.66)
    co.setv((4, 11, 1, 0), title='点「版本选择」，等列表出现',
            end=8.83, hide=4.59, lens=(509, 240, 906, 556))
    co.setv((4, 12, 0, 0), title='选中刚装好的实例')
    co.setv((4, 12, 1, 0), title='回到「启动」页核对名字')
    co.NOTES[4, 11, 0, 0] = ('看大按钮的下方', '当前实例名', '新装默认叫 Motiquies', '旧实例名可能带版本号')
    co.MOVES[4, 11, 1, 0] = ('left', 4.54, '版本选择', '等实例列表加载完成再选')
    co.MOVES[4, 12, 0, 0] = ('left', 4.34, '选刚装的实例', '新装默认叫 Motiquies')
    co.NOTES[4, 12, 1, 0] = ('回到启动页', '核对名字', '列表加载完仍找不到', '去任务列表看安装结果', '失败时转到 12A')
    co.NOTES[5, 8, 0, 0] = ('旧实例名可能不同', 'Motiquies', '新安装默认用这个名字', '如果已经有同名实例', '只给新实例另取名字')
    co.MOVES[4, 14, 0, 0] = ('left', 12.57, '离线账号', '进本服仍然需要联网')
    co.setv((4, 7, 0, 0), title='新装默认叫 Motiquies')
    # Follow the HMCL click through the recorded network error. The
    # next shot is a separate already-installed instance, not a successful
    # result of this deliberately offline recording.
    co.setv((5, 8, 1, 0), end=40.19, lens=(526, 246, 867, 552))
    co.MOVES[5, 8, 1, 0] = ('left', 35.05, '安装', '下载中断时看 12A')
    co.setv((5, 2, 1, 0), lens=(500, 244, 924, 565))
    co.setv((5, 3, 0, 0), lens=(495, 240, 933, 560))
    # Retain the red "download not provided" strip appearing after the
    # click. The earlier insert framed the blue desktop below the window.
    co.setv((5, 3, 0, 0), end=13.40)
    co.setv((5, 3, 1, 0), begin=13.40, end=14.03, appear=13.42,
            rect=(526, 729, 454, 30), lens=(468, 536, 589, 310))
    co.NOTES[5, 2, 0, 0] = ('已有 PCL2', '看启动页', '这台电脑还没有实例', '已有游戏请保留原目录')
    co.MOVES[5, 2, 1, 0] = ('left', 4.81, '版本选择', '显示无可用版本也可以看左边')
    co.setv((5, 10, 1, 0), rect=(1105, 702, 237, 65))
    co.setv((3, 2, 0, 0), what='以下载页为例')
    co.setv((3, 4, 0, 0), appear=7.08)

    # 02B. The web page has its own scroll animation. A rectangle shown
    # before it settles would highlight the Android APK or the standard ZIP.
    from dataclasses import replace
    import labfilm
    page = labfilm.notes[4, 26]
    for row, at, rect in ((2, 3.53, (375, 704, 334, 47)),
                          (3, 5.12, (376, 596, 109, 65))):
        page[row] = (replace(page[row][0], appear=at, rect=rect), *page[row][1:])
    trail_plan._pc_guide_ready = True


def draw(pl, b, c, fr):
    """Return True only for the explicitly recut concept shots and close-ups."""
    i = pl.i
    if getattr(i, 'episode', '') not in ROUTES:
        return False
    from pc_guide_scenes import resolve
    renderer = resolve(i)
    if renderer is None:
        return False
    from pen import white
    from director import subtitle
    c.clear(white)
    c.save()
    try:
        renderer(pl, c, fr)
    finally:
        c.restore()
    subtitle(c, i, fr, False)
    return True
