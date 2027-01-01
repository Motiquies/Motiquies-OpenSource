"""Each line is one decision or one path. A blank value means the footage speaks for itself.
No frame ranges or source coordinates are discarded. The rendered and searchable captions
share the same clock. Ranges cover consecutive cuts, including the indicated last ID.
"""
from math import ceil

SAFETY = {
 'A01:A02':'从「开始」打开「设置」。',
 'A03:A04':'Windows 10 的「更新和安全」里，|有「Windows 安全中心」。',
 'A05:A06':'打开安全中心，找「病毒和威胁防护」。|也可以直接在开始菜单搜索「Windows 安全中心」。',
 'A07':'这里显示「360 安全卫士 已打开」。|先记住电脑正在用哪款防护软件。',
 'B01':'在「谁在保护我？」下面找「管理提供程序」。|窗口较小时往下滚动。',
 'B02:B03':'展开「防病毒」。现在由 360 负责实时检查。|下面的 Windows 防火墙是另一项。',
 'C01:C02':'以更换 360 安全卫士为例。|如果只是别的软件在弹广告，不用动防病毒软件。',
 'C03:C05':'从「设置」首页进「应用」，再找「应用和功能」。|Windows 11 里叫「安装的应用」。',
 'C06:C08':'认准要卸载的完整名称。|以「360 安全卫士」为例，连续确认两次「卸载」。',
 'C09:D01':'',
 'D02':'选右侧的「忍心离开」。',
 'D03':'下一页的「继续卸载」在左下角，字比较小。',
 'D04':'确认要卸载的是旧防护软件，再选「是」。',
 'D05':'问卷可以不填。',
 'D06':'右下角提示病毒防护已关闭。|在新防护接手前，先别下载或运行新文件。',
 'D07':'',
 'D08:D09':'完成页下方三项都涉及删除资料，先留空。|保留隔离文件和记录，别直接还原。',
 'D10:D11':'',
 'E01:E03':'保存好工作，再从「开始」的电源菜单选「重启」。',
 'E04':'',
 'E05':'如果提示仍有程序在运行，先确认内容已保存。|不确定就取消重启，回去保存。',
 'F01:F03':'重启后，沿原路回到安全中心，查谁已接手。',
 'F04':'看见「已停止支持」？这是系统更新提醒。|先确认 Windows 还能获得安全更新。',
 'F05:F06':'',
 'F07:F08':'例如黄标写着「篡改防护」已关。|记下这项提醒，再单独检查实时保护。',
 'F09:F10':'「管理提供程序」显示暂不支持时，|还可以从实时保护设置核实。',
 'G01:G03':'在「病毒和威胁防护」页面，|找到「病毒和威胁防护设置」下的「管理设置」。',
 'G04':'查看 Defender 的「实时保护」。|这里显示「开」，说明它正在检查文件。',
 'G05':'还有黄标就点开查看原因。|例如「篡改防护」关闭时，按安全中心提示处理。',
 'H04':'按 Ctrl 和 J 打开浏览器下载记录，点文件夹图标。|以火绒为例，先点一下刚下载的安装包。',
 'H05:H07':'右击安装包，打开「属性」，找到「数字签名」。',
 'H08:H09':'选中签名者，再看「详细信息」。',
 'H10:H11':'这里显示签名正常，签名者为北京火绒网络科技有限公司。|签名异常或出现风险警告，先停下。',
 'H12:H13':'',
 'I01':'遇到系统授权提示，核对程序、发布者和来源。|对不上就取消。',
 'I02':'',
 'I03':'先读协议和隐私说明，自己决定是否同意。|留意下方有没有附带安装选项。',
 'I04':'默认位置合适，也没有额外勾选的程序，就选「极速安装」。',
 'I05:I06':'',
 'I07':'安装完成后，还要核实 Windows 认出了哪款防护软件。',
 'I08':'',
 'J01:J04':'',
 'J05:J09':'回到 Windows 安全中心的「病毒和威胁防护」。',
 'J10:J11':'页面显示「火绒安全软件 已打开」。|再看「管理提供程序」。',
 'J12':'「防病毒」一栏里，火绒已开启，Defender 已关闭。|现在有一款在做实时检查。',
 'J13':'Windows 防火墙仍然开启。',
 'J14':'「Web 保护」单列。这里的空缺不等于没有防病毒软件。',
 'J15':'还要检查病毒库和防护状态，确认更新正常。'
}
TOOLS = {
 'B01':'找到刚下载的 7-Zip 安装包。|名字通常以 7z 开头。确认来源和系统类型相符后再打开。',
 'B02:B03':'保留默认位置，选 Install 安装。',
 'B04':'出现 is installed 就装好了。',
 'B05':'',
 'C01':'已有能用的浏览器，可以跳过安装。|这里用 Chrome 示范签名怎么查。',
 'C02:C03':'右击安装包，选「属性」，再看「数字签名」。',
 'C04:C05':'选中 Google LLC，打开「详细信息」。',
 'C06':'这里写着「此数字签名正常」。',
 'C07:C08':'',
 'D01:D03':'右击安装包，选「属性」。例如这份 7-Zip 没有签名页。|先核对官网和文件校验值，拿不准就用系统自带解压。',
 'D04':'',
 'E01':'以 Chrome 为例，确认来源和签名后，双击安装包。',
 'E02:E04':'如果出现 INVALID_OPTION，先记下这行报错。|Chrome 没装好，也可以用已有的浏览器继续。',
 'E05':'',
 'F01:F02':'要看压缩包里有什么，在「开始」里打开|7-Zip File Manager，也就是 7-Zip 文件管理器。',
 'F03:F04':'',
 'F05:G01':'双击「电脑」，打开保存文件的那个盘。|例如文件放在 C 盘的桌面，就选 C 盘。',
 'G02:G03':'打开 Users（用户），再打开以你账号命名的文件夹。|你的文件放在别处，就按实际位置找。',
 'G04':'Desktop 是桌面，Downloads 是下载。|按你保存的位置选。',
 'G05':'例如有几个同名的「练习资料」。|要找压缩包，选名字末尾是 .zip 的那一项。',
 'G06':'能看到包里的「练习资料.txt」。|现在只是在查看，还没解压。',
 'G07:G08':'',
 'J01':'',
 'J02:J03':'例如用 Windows 自带的 Edge。|点蓝绿色图标，在顶部地址栏里输入官网地址。',
 'K01:K03':'',
 'K04':'需要播放器时，核对来源和文件名，再打开 VLC 安装包。',
 'K05':'',
 'L01':'安装语言选「中文（简体）」。',
 'L02:L03':'',
 'L04':'先读许可协议，同意再继续。',
 'L05:L06':'展开「选择安装的类型」看区别。|只想播放视频，选「推荐」即可，不必勾齐所有组件。',
 'L07:L08':'快捷方式和插件按需保留。|这里保留默认安装位置。',
 'L09':'',
 'L10:L11':'勾选「运行 VLC」，装好就能试着打开。',
 'M01:M02':'左上角这份网络选项属于 VLC。',
 'M03':'需要办公软件时才安装 LibreOffice。',
 'M04:M05':'VLC 的第一项允许联网查封面，第二项定期检查新版。|两项可以分别决定。',
 'M06':'',
 'N01:N02':'',
 'N03':'LibreOffice 的「常见」安装已包含日常组件。',
 'N04:N05':'上面一项放桌面图标，下面一项让它开机运行。|这里仅保留桌面图标。',
 'N06':'',
 'O01':'「文件正在被使用」表示有程序占着安装需要的文件。|先保存正在做的工作。',
 'O02:O03':'暂时不能关掉这些程序，可以选第二项继续安装。|保存文件后，记得重启电脑。',
 'O04':'',
 'O05':'不同阶段的进度条会重新走。|看到上方任务在变，就不用再开一份安装程序。',
 'O06:O08':'',
 'P01':'选「是」会马上重启。工作还没保存，先选「否」。',
 'P02:P04':'',
 'P05:P07':'保存好以后，从「开始」的电源菜单选「重启」。',
 'P08':'',
 'Q01':'桌面上没放快捷方式，可以从「开始」打开 LibreOffice。',
 'Q02':'',
 'Q03':'要写文档，选「新建」下面的「Writer 文本文档」。',
 'Q04:Q05':'初次使用可能会询问外观偏好，保留默认即可。',
 'Q06:Q07':'白纸上的竖线开始闪动，就能打字了。|「未命名」是新文档，写好的内容记得保存。'
}
SCAN = {
 'E01':'扫描时看左下角，等到出现「扫描完毕」。',
 'F01':'扫描完毕后，表格仍然是空的。|这只代表没有匹配项，不能据此判断电脑一定安全。'
}

def refine(key,items):
    """Give one caption a continuous life across the shots it explains."""
    notes={'01B':SAFETY,'01C':TOOLS,'01D':SCAN}.get(key,{})
    seq={e.id:j for j,e in enumerate(items)}
    assigned=set()
    for span,text in notes.items():
        r=span.split(':')
        if r[0] not in seq and r[-1] not in seq:continue
        g=items[seq[r[0]]:seq[r[-1]]+1]
        assert g and not assigned.intersection(e.id for e in g),span
        assigned.update(e.id for e in g)
        ticks=0
        for e in g:
            assert e.scene=='take' and e.rate and e.src1>e.src0
            native=ceil((e.src1-e.src0)*60/e.rate)
            if native>e.n+2:  # The only accelerated footage is an already flagged wait.
                keep=min(e.n, (4 if text else 3)*60)
                if e.tap:keep=e.n
                e.n=keep
            else:
                # Readable choices stay in view, incidental actions play at source speed.
                e.n=max(43,native,72 if e.tap and text else 0)
            if not text:
                e.focus=()
                e.rect=()
            ticks+=e.n
        if text:
            minimum=max(148,ceil((len(text.replace('|',''))/7.42+.34)*60))
            delta=max(0,minimum-ticks)
            left=delta
            for e in g[:-1]:
                more=int(delta*e.n/ticks)
                e.n+=more
                left-=more
            g[-1].n+=left
            ticks+=delta
        duration=min(ticks,max(310,ceil((len(text.replace('|',''))/6.6+.75)*60))) if text else 0
        # Time the explanation to the demonstration, not the next close or slow screen.
        if text and ticks-duration<85:duration=ticks
        local=0
        for e in g:
            e.offset=local
            e.speak=duration
            e.text=text
            if e.speed()>1.10:e.side=f'等待 ×{e.speed():.1f}'.rstrip('0').rstrip('.')
            elif e.speed()<.96:e.side=f'慢放 ×{e.speed():.2f}'
            else:e.side='原速'
            local+=e.n
        assert ticks==local
    for e in items:
        if e.side in {'教学机实拍','实拍','实拍演示'}:e.side='原速'
        if not hasattr(e,'speak'):
            e.offset=0;e.speak=e.n

def captions(items):
    for e in items:
        if e.speak and not e.offset and e.text:
            yield (e.first,e.first+e.speak,e.text.replace('|','\n'))
