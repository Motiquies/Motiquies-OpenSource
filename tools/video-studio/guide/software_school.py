"""Shared comparison and practice content for the public help page & downloadable guide."""

from pathlib import Path
from html import escape as h
import re

ms = "https://support.microsoft.com/zh-cn/windows/"
edge = "https://support.microsoft.com/zh-cn/edge/"
urls = {
    "zip": ms + "experience/storage-filemanagement/zip-and-unzip-files",
    "7zip": "https://www.7-zip.org/download.html",
    "chrome": "https://www.google.com/chrome/",
    "security": ms
    + "security/threat-malware-protection/virus-and-threat-protection-in-the-windows-security-app",
    "huorong": "https://www.huorong.cn/",
    "uninstall": ms + "apps/uninstall-or-remove-apps-and-programs-in-windows",
    "notify": edge + "manage-website-notifications-in-microsoft-edge",
    "fav": edge + "import-your-favorites-and-passwords-in-microsoft-edge",
    "extension": edge + "add-turn-off-or-remove-extensions-in-microsoft-edge",
    "startup": ms + "experience/startup-boot/configure-startup-applications-in-windows",
    "default": ms + "apps/change-default-apps-in-windows",
    "pua": ms + "security/protect-your-pc-from-potentially-unwanted-applications",
    "video": "https://www.videolan.org/vlc/",
    "office": "https://zh-cn.libreoffice.org/",
    "process": "https://learn.microsoft.com/zh-cn/sysinternals/downloads/process-explorer",
    "support": ms + "deployment/updates-lifecycle/windows-10-support-has-ended-on-october-14-2025",
    "help": "help/asking-for-help.html",
    "install": "help/launcher-import.html",
    "import": "help/migrator.html",
}
# Scenario / unnecessary additions / first option / specialist alternative / test / action links.
pairs = [
    (
        ("浏览网页", "Web browsing"),
        (
            "360 安全浏览器、2345 浏览器等带来的陌生首页或重复入口",
            "Unexpected homepages or duplicate browser shortcuts after installing apps such as 360 or 2345",
        ),
        (
            "先用已有的 Microsoft Edge。只为上网，无需再装一个浏览器。",
            "Start with Edge if it is already installed. Basic browsing needs only one browser.",
        ),
        (
            "办公或插件确有兼容要求时再装 Chrome。选「从 HTML 文件导入」恢复书签。",
            "Use Chrome if a work site or extension needs it. Restore your bookmarks from the saved HTML file.",
        ),
        (
            "关掉浏览器，从开始菜单重开，再用收藏夹访问熟悉的网站。",
            "Reopen from Start, then open a familiar site from Favorites.",
        ),
        [("fav", "导入收藏夹", "Import favorites"), ("chrome", "Chrome 官网", "Chrome")],
    ),
    (
        ("解压文件", "Opening archives"),
        (
            "好压、360 压缩、快压等重复接管 .zip 或占用右键菜单",
            "Duplicate ZIP handlers and context menus from HaoZip, 360 ZIP, KuaiZip or similar apps",
        ),
        (
            "普通 ZIP 交给文件资源管理器。右击文件，选「全部提取」或「全部解压缩」，选空文件夹。",
            "Use File Explorer for ordinary ZIPs. Right-click the file, choose Extract All and use a new empty folder.",
        ),
        (
            "系统打不开 .7z、分卷或加密包时再考虑 7-Zip。先核对格式和密码。",
            "Consider 7-Zip for unsupported .7z, split or encrypted archives. Check the format and password first.",
        ),
        (
            "打开解压出的文件夹，确认里面的文件可读。标准整合包 ZIP 留给启动器直接导入。",
            "Open a file from the extracted folder. The standard modpack ZIP goes straight into the launcher.",
        ),
        [("zip", "系统解压方法", "Using Explorer"), ("7zip", "7-Zip 官网", "7-Zip")],
    ),
    (
        ("安全防护", "Device protection"),
        (
            "两套实时杀毒并存，或额外装了加速球、清理助手、资讯面板",
            "Two real-time antivirus products or extra “boost”, cleanup and news panels",
        ),
        (
            "先卸不需要的独立附加工具。保留一套正常更新的实时防护。Windows 自带 Microsoft Defender 防病毒。",
            "Remove unwanted standalone extras first. Keep one active, updated provider. Microsoft Defender Antivirus is built into Windows.",
        ),
        (
            "要换防护，先准备好可信来源和恢复办法。按旧产品说明卸载、重启并核对安全中心。需要独立产品时可选火绒个人版。",
            "Plan a safe handover first. Follow the existing provider’s uninstall steps, restart and verify Windows Security. Huorong Personal is an optional alternative.",
        ),
        (
            "在「病毒和威胁防护」确认提供程序和更新状态。无人防护就暂停联网下载，找可信人员处理。",
            "Check provider and update status in Virus & threat protection. If unprotected, pause downloads and get trusted help.",
        ),
        [("security", "查保护状态", "Check protection"), ("huorong", "火绒官网", "Huorong")],
    ),
    (
        ("PDF 与图片", "PDFs and images"),
        (
            "只为看一张图或一份 PDF，被带装了看图、转换、弹窗助手",
            "Image viewers, converters or notification add-ons bundled for a single file",
        ),
        (
            "看 PDF 可用 Edge，看照片可用「照片」，简单标记可用「画图」。",
            "Read PDFs with Edge, view pictures in Photos and make simple marks in Paint.",
        ),
        (
            "阅读、填写和编辑是三种需求。涉及合同、证件时，只使用信任的本地或单位指定工具。",
            "Reading, filling and editing are different jobs. For private documents use trusted local or approved tools.",
        ),
        (
            "打开练习副本，翻页或放大，再关掉重开。不要把证件传给免费转换网站。",
            "Open a sample copy, zoom or turn a page, then reopen. Keep identity documents off conversion sites.",
        ),
        [("default", "按扩展名设置", "Set defaults")],
    ),
    (
        ("壁纸、桌面与开始菜单", "Wallpaper, desktop and Start"),
        (
            "不需要的动态壁纸、桌面整理、任务栏美化和仿开始菜单",
            "Unwanted wallpaper, desktop organizers, taskbar themes or replacement Start menus",
        ),
        (
            "整理工具可能代管文件。先查看文件位置并复制备份，有「还原桌面」时先按工具说明还原，再卸载。",
            "A desktop organizer may manage real files. Locate and back them up. Restore the desktop using the app’s own instructions before uninstalling.",
        ),
        (
            "用「设置 → 个性化」设置背景、开始菜单和任务栏。右击常用程序可固定到任务栏。",
            "Use Settings → Personalization to choose your background, Start and taskbar. Pin apps you use.",
        ),
        (
            "重启后在文件资源管理器中核对桌面文件。取消固定只会移走入口。",
            "After restart check desktop files in Explorer. Unpinning only removes a shortcut.",
        ),
        [("uninstall", "卸载应用", "Remove an app")],
    ),
    (
        ("搜索、AI 与下载", "Search, AI and downloads"),
        (
            "开机驻留的搜索栏、AI 助手、下载器和浏览器扩展",
            "Resident search bars, AI assistants, download helpers or browser add-ons",
        ),
        (
            "找文件用文件资源管理器搜索。普通下载用浏览器，按 Ctrl + J 查看下载。没有 AI 需求就留空。",
            "Search for files in Explorer. Download in your browser and press Ctrl + J to check downloads. Skip AI tools if you do not need one.",
        ),
        (
            "只偶尔用的服务可收藏官网。先查读写文档、访问网页的权限，再决定是否安装扩展。",
            "Bookmark occasional services. Check document and site access before adding an extension.",
        ),
        (
            "重开浏览器，确认默认搜索和新标签页正常，任务栏没有陌生浮窗。",
            "Restart the browser. Check search, the new tab and unwanted floating panels.",
        ),
        [
            ("extension", "移除 Edge 扩展", "Remove extensions"),
            ("notify", "管理网站通知", "Site permissions"),
        ],
    ),
    (
        ("视频与办公", "Media and office files"),
        (
            "播放器推荐组件、在线文档助手或重复办公套件",
            "Promoted media add-ons, document helpers or duplicate office suites",
        ),
        (
            "播放先试系统已有的播放器。编辑文档先用已有的可信办公套件。能完成工作就无需再装。",
            "Try the existing player or a trusted office suite first. Stop there if it does what you need.",
        ),
        (
            "格式不支持时可试 VLC。需要离线写文档做表格可选 LibreOffice。不熟悉的文档别启用宏。",
            "For unsupported media try VLC. LibreOffice can edit documents offline. Keep macros off in unfamiliar files.",
        ),
        (
            "试播一段视频。文档另存副本，重新打开，核对排版和公式。",
            "Play a clip. Save a document as a copy, reopen, and check layout and formulas.",
        ),
        [("video", "VLC 官网", "VLC"), ("office", "LibreOffice 官网", "LibreOffice")],
    ),
    (
        ("排查开机弹窗", "Tracking down pop-ups"),
        (
            "反复推荐装一键管家、驱动大师或注册表清理器",
            "Repeated offers for one-click optimizers, driver updaters or registry cleaners",
        ),
        (
            "通常无需新工具。先看窗口上的来源、任务栏图标和「已安装的应用」，按安装日期找线索。",
            "Start with the sender, taskbar icon and Installed apps sorted by date. No new utility is usually needed.",
        ),
        (
            "想深入了解，可用 Ctrl + Shift + Esc 打开任务管理器，只核对应用名。进阶可从微软了解 Process Explorer。",
            "Press Ctrl + Shift + Esc to inspect app names in Task Manager. For further study see Microsoft Process Explorer.",
        ),
        (
            "对应到具体应用再卸载。没有证据时别结束陌生进程、停系统服务或删注册表。",
            "Match the app before removing it. Leave unfamiliar processes, system services and registry entries alone.",
        ),
        [("startup", "查看启动应用", "Startup apps"), ("process", "进阶阅读", "Advanced reading")],
    ),
]

drills = [
    (
        (
            "便携版 ZIP 上出现了好压图标，下载坏了吗？",
            "A portable ZIP now has a HaoZip icon. Is the download broken?",
        ),
        (
            "图标提示打开方式。右击 → 属性，先看扩展名和打开方式。核对官网下载的文件与校验值。卸掉不需要的重复工具后，用资源管理器把整个便携包解压到空文件夹。",
            "The icon can reflect the default app. Right-click → Properties. Check type, handler and the official checksum. Remove unwanted duplicates and extract the entire portable ZIP to an empty folder with Explorer.",
        ),
    ),
    (
        (
            "浏览器关了还弹广告，应该先装拦截器吗？",
            "The browser is closed but ads continue. Install a blocker?",
        ),
        (
            "先看通知署名。有网址就进浏览器设置搜索「通知」，仅撤销该站的许可。有应用名就查已安装列表。关浏览器后，获准的网站也可能继续发通知。",
            "Read the sender first. For a domain, search browser settings for notifications and revoke that site alone. For an app, check Installed apps. Websites may still send notifications after closing a browser.",
        ),
    ),
    (
        (
            "卸载页上有「一键修复」「反馈问题」「忍痛卸载」，该选谁？",
            "The wizard offers repair, feedback or uninstall. Which one removes it?",
        ),
        (
            "读最后的动词。备份核实后选「卸载」，跳过顺带推荐。等它说完成，刷新列表，重启后再试。图标没了还不能证明卸完。",
            "After checking your backups choose Uninstall. Decline extras. Wait for completion, refresh the list, restart and retest. A missing shortcut proves little.",
        ),
    ),
    (
        (
            "同一天安装的 Visual C++ 和显卡驱动也删吗？",
            "Should I remove Visual C++ and graphics drivers installed the same day?",
        ),
        (
            "先保留。安装日期只是线索。按完整名称、发布者、实际用途交叉核对。系统组件、运行库、驱动和单位管理程序交给维护人员。",
            "Leave them. Dates are clues. Cross-check full product name, publisher and purpose. Leave runtimes, drivers, system and managed software to your administrator.",
        ),
    ),
    (
        ("怎样识别仿冒下载页？", "How can I spot a lookalike download site?"),
        (
            "7-zip.org.example.com 的域名归 example.com，和 7-zip.org 不同。用下面的官网链接核实。文件大小、图标、HTTPS 或「高速」标签都不能单独证明可信。",
            "7-zip.org.example.com is under example.com. Compare it with 7-zip.org using the link here. Size, icon, HTTPS and “fast download” labels alone cannot prove a file is safe.",
        ),
    ),
    (
        (
            "重启后主页又被改，或防护软件提示文件有风险怎么办？",
            "What if a homepage reverts or protection flags a file?",
        ),
        (
            "先停安装，保留原文件和防护记录，核对扩展、启动项与策略提示。更新现有防护后扫描。复发就带上时间、软件全名、已做过的步骤和打码截图求助，别反复关杀软、加白或删服务。",
            "Pause setup, keep protection history and check extensions, startup apps and management notices. Update the active protection and scan. If it recurs, report the time, app, steps and redacted screenshots. Leave protection and system services on.",
        ),
    ),
]


def matrix(both, offline=False):
    def anchor(key, zh, en):
        u = urls[key]
        if offline and not u.startswith("https:"):
            u = "https://motiquies.yuchan.moe/" + u
        return '<a href="' + h(u, quote=True) + '">' + both(zh, en) + "</a>"

    def line(label, value):
        return "<p><b>" + both(*label) + "</b>" + both(*value) + "</p>"

    chunks = []
    for i, (title, symptom, first, alternative, check, links) in enumerate(pairs):
        chunks.append(
            '<section class="tool-card"><h3><small>'
            + f"{i + 1:02}"
            + "</small>"
            + both(*title)
            + "</h3>"
            + line(("常见困扰", "What changed"), symptom)
            + line(("先用什么", "Start with"), first)
            + line(("何时换工具", "If needed"), alternative)
            + line(("自己验证", "Check your work"), check)
            + '<div class="learn-links">'
            + " ".join(anchor(*l) for l in links)
            + "</div></section>"
        )
    return '<div class="choice-board">\n' + "\n".join(chunks) + "\n</div>"


def practice(both):
    return (
        '<div class="practice-set">'
        + "\n".join(
            "<details><summary>" + both(*a) + "</summary><p>" + both(*b) + "</p></details>"
            for a, b in drills
        )
        + "</div>"
    )


def chapters(section, both, p, card, cards, more, link):
    section(
        "replace",
        "卸载完，再选工具",
        "Choose tools after removal",
        p(
            "卸载后重启。先试系统已有的工具，遇到具体限制再装一款。下面的名称是识别线索。自己需要、来源可信、能正常工作的软件可以保留。",
            "After uninstalling, restart. Try built-in options first and add one tool only for an unmet need. Product names are examples. Keep tools you chose, trust and use.",
        ),
        matrix(both),
        more(
            link("#practice", "做六个小练习", "Try six scenarios"),
            link("#defaults", "核对默认应用", "Check default apps"),
        ),
    )
    section(
        "download-check",
        "学会自己选软件",
        "Evaluate a new tool",
        p(
            "能说清要解决的一个问题、软件从哪里来、需要哪些权限、以后从哪里卸载，再决定是否安装。",
            "Before installing, name the problem, identify the source, check permissions and locate the uninstall option.",
        ),
        cards(
            card(
                "从官网进，不跟着弹窗走",
                "Start with the official site",
                "手动打开已核对的官网。看地址栏的域名，跳转后再看一次。优先选直接下载。点开后如果只是「高速下载器」或另一个软件市场，先退出。",
                "Use a verified link and check the domain again after redirects. Prefer direct downloads. Exit a separate download manager or marketplace you did not request.",
            ),
            card(
                "核对名称和系统类型",
                "Match the product and system",
                "在「设置 → 系统 → 关于」看「系统类型」。选对应的 x64、ARM64 或 x86。按 Ctrl + J 找到下载，右击文件看属性。有数字签名时查发布者；无签名要另核对来源和公开校验值。",
                "Check System type under Settings → System → About. Match x64, ARM64 or x86. Press Ctrl + J to locate the file. Check Properties for its publisher if signed. For unsigned files verify the source and published checksum separately.",
            ),
            card(
                "留意安装页底部的选项",
                "Review optional extras",
                "每次只装一款。展开「自定义」或「更多选项」，取消不需要的首页、默认应用、开机启动、桌面助手和其他推荐。无法拒绝时退出，回到内置工具。",
                "Install one program at a time. Review custom options and decline homepage, default app, startup, toolbar and bundled offers you do not need. If required, cancel and use the built-in tool.",
            ),
            card(
                "测试一个日常任务",
                "Try one ordinary task",
                "装前记下预期。装后打开一个练习文件，重启再试。多了不需要的东西就按名称查清，卸载独立组件。只改一个地方再复查，才能知道是哪一步有效。",
                "Write down what you want to work. Try a sample file now and again after restarting. Identify new extras and uninstall unwanted standalone apps. Check after each change.",
            ),
        ),
        more(
            link(urls["pua"], "微软 · 不需要的应用", "Microsoft · Unwanted apps"),
            link(urls["support"], "Windows 10 支持说明", "Windows 10 support"),
        ),
    )


def questions(section, both, p, more, link):
    section(
        "practice",
        "下次遇到，你会怎么做",
        "Try it yourself",
        p(
            "先想好第一步，再点开问题核对理由。用自己新建的空文件夹和练习文件试一遍。",
            "Decide your first step before opening each answer. Use a new folder and disposable sample files.",
        ),
        practice(both),
        more(
            link(urls["notify"], "微软 · 网站通知", "Site notifications"),
            link(urls["extension"], "微软 · 扩展", "Extensions"),
            link("help/asking-for-help.html", "带上什么来求助", "What to report"),
        ),
    )


css = """
.choice-board{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(16px,2vw,30px);margin:28px 0 32px}
.choice-board .tool-card{box-sizing:border-box;min-width:0;display:flex;flex-direction:column;gap:12px;padding:clamp(20px,2.2vw,34px);background:var(--learn-bg,#fff);border:1px solid var(--learn-edge,#dce6e5);border-top:3px solid var(--learn-accent,#0b8688);border-radius:9px;box-shadow:0 12px 30px #15384808;break-inside:avoid}
.choice-board .tool-card h3,.choice-board .tool-card p,.practice-set details p{margin:0!important;max-width:none!important;overflow-wrap:anywhere}
.choice-board .tool-card h3{font-size:clamp(20px,1.65vw,28px);line-height:1.42}
.choice-board .tool-card h3 small{font:600 16px/1.45 ui-monospace,monospace;color:var(--learn-link,#066a6e);margin-right:.8em;vertical-align:middle}
.choice-board .tool-card p,.practice-set details p,.practice-set details summary{font-size:clamp(16px,1.08vw,20px);line-height:1.71;color:var(--learn-copy,#385459)}
.choice-board .tool-card p b{color:var(--learn-em,#1b4044);margin-inline-end:.62em;font-weight:680}
.choice-board .tool-card p:nth-of-type(2) b,.choice-board .tool-card p:nth-of-type(4) b{color:var(--learn-link,#066a6e)}
.choice-board .learn-links{margin-top:auto;display:flex;flex-wrap:wrap;gap:8px 24px;padding-top:10px}
.choice-board .learn-links a{font-size:16px;line-height:1.65;color:var(--learn-link,#066a6e);font-weight:600;text-decoration-line:underline;text-decoration-thickness:1px;text-underline-offset:4px}
.practice-set{display:grid;gap:12px;margin:23px 0 32px}
.practice-set details{background:var(--learn-bg,#fff);border:1px solid var(--learn-edge,#dce6e5);border-radius:9px;padding:0 22px;break-inside:avoid}
.practice-set details summary{display:list-item;cursor:pointer;font-weight:600;color:var(--learn-em,#1b4044);padding:17px 0}
.practice-set details summary::marker{color:var(--learn-link,#066a6e)}
.practice-set details[open] summary{color:var(--learn-link,#066a6e)}
.practice-set details[open] p{padding:0 0 20px}
@media (max-width:820px){.choice-board{grid-template-columns:minmax(0,1fr)}.choice-board .tool-card{padding:18px}.practice-set details{padding:0 17px}}
"""


def handout(dest):
    both = lambda z, e: h(z)
    index = "".join(
        '<a href="#' + a + '">' + b + "</a>"
        for a, b in [
            ("start", "卸载顺序"),
            ("choose", "替换对照"),
            ("verify", "选工具"),
            ("practice", "六个练习"),
        ]
    )
    steps = [
        (
            "看来源",
            "先不要点推广。通知上的网址代表网站权限，软件名可对应到应用。真正拦截文件的安全警告要先停下，记下来源、时间和文件路径。",
        ),
        (
            "留好资料",
            "公司或学校电脑先找管理员。自己的电脑先保存并退出游戏、启动器。导出书签为 HTML，复制文档和旧游戏目录到别处，实际打开备份，确认能重新登录。",
        ),
        (
            "逐个卸载",
            "按 Win + I → 应用。Win10 进「应用和功能」，Win11 进「已安装的应用」。核对名称和发布者后，点应用或右侧三点 → 卸载。找不到就打开控制面板 → 程序和功能。",
        ),
        (
            "读清选择",
            "留意「仍要卸载」「忍痛卸载」。跳过推荐和保留弹窗，别清除个人资料。等提示完成再刷新。驱动、运行库和不明系统组件先保留。",
        ),
        (
            "重启检查",
            "看安全中心是否仍在保护。再次检查应用列表。若只剩网站通知，撤销对应网站的权限。记录已做的事，不要照抄清理命令。",
        ),
        (
            "然后再装",
            "先试系统自带功能。有具体需求，才按下表从官网安装一款。设置 → 应用 → 默认应用，分别核对网页、ZIP 和 PDF。重开浏览器并复查启动页、搜索、扩展和通知。",
        ),
    ]
    cards = "".join("<li><strong>" + a + "</strong><p>" + b + "</p></li>" for a, b in steps)
    html = (
        """<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>软件替换对照与练习 · Motiquies 01A</title><style>
*{box-sizing:border-box}html{scroll-padding-top:24px}body{margin:0;color:#19373e;background:#f6faf9;font:17px/1.75 "HarmonyOS Sans SC","Microsoft YaHei",system-ui,sans-serif}main{max-width:1210px;margin:auto;padding:clamp(16px,4vw,58px)}a{color:#076a72;text-underline-offset:5px}header{padding:20px 0 28px;border-bottom:1px solid #bcd6d4}header strong{color:#076e73;letter-spacing:.04em}nav{display:flex;gap:11px 25px;flex-wrap:wrap}nav a{font-weight:bold}h1{font-size:clamp(32px,5vw,56px);line-height:1.25;letter-spacing:-.03em;margin:14px 0 12px}h2{font-size:clamp(25px,3vw,33px);margin:38px auto 12px;line-height:1.45}p{margin:.55em 0 1.1em}ol{padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:18px;list-style:none;counter-reset:step}li{padding:18px 22px;background:white;border:1px solid #deebe9;border-radius:9px;break-inside:avoid}li:before{counter-increment:step;content:counter(step,decimal-leading-zero);font:600 16px monospace;color:#007477;margin-right:.75em}li p{font-size:16px;margin:8px 0 0}aside{background:#e4f4f1;border-left:4px solid #149697;padding:14px 22px;margin-top:24px}small a{overflow-wrap:anywhere}
"""
        + css
        + """
@page{size:A4;margin:13mm 12mm}
@media print{body{background:white;font-size:10.7pt;line-height:1.55}main{padding:0}h1{font-size:26pt}header{padding:0 0 6pt}h2{font-size:17pt;margin:15pt 0 7pt}nav{display:none}ol{grid-template-columns:1fr 1fr;gap:8pt}li{padding:9pt}li p{font-size:10.6pt}#choose,#verify{break-before:page}.choice-board{display:block;margin:0}.choice-board .tool-card{display:block;box-shadow:none;padding:7pt 10pt;margin:7pt 0}.choice-board .tool-card h3{font-size:13pt}.choice-board .tool-card p,.practice-set details p,.practice-set details summary,.choice-board .learn-links a{font-size:10.1pt;line-height:1.5}.choice-board .learn-links{padding-top:2pt}.choice-board .tool-card:nth-child(5){break-before:page}.practice-set{gap:6pt}.practice-set details summary{padding:6pt 0}.practice-set details[open] p{padding:0 0 6pt}a{color:inherit}aside{padding:8pt 12pt}small{font-size:9pt}}
</style><main><header><strong>Motiquies　/　01A　电脑实用课</strong><h1>电脑里这么多软件，留哪个？</h1><p>电脑能直接完成的事，少装一款就少维护一款。先用这张表处理一个困扰，再自己做六个判断。</p><nav>"""
        + index
        + """<a href="01A-实拍找按钮.html">在实拍上找按钮</a></nav></header><h2 id="start">备份 → 卸载 → 重启 → 按需安装</h2><ol>"""
        + cards
        + """</ol><aside>出现「请付款」「提供验证码」「远程控制」或不认识的权限请求，先停下来。写下遇到的情况和时间。不要把密码、个人目录、更新令牌或完整书签发到群里。</aside>
<p>拿不准时先核对<a href=\""""
        + urls["uninstall"]
        + """">微软的卸载步骤</a>和<a href=\""""
        + urls["pua"]
        + """">不需要的应用防护</a>。本课实录使用隔离的 Windows 10 教学机。普通 Windows 10 已于 2025 年 10 月 14 日结束支持，请核对<a href=\""""
        + urls["support"]
        + """">自己的系统支持状态</a>。</p>
<h2 id="choose">按用途选工具</h2><p>名称用于识别常见情形。以有没有主动选择、是否需要、能不能正常退出和卸载来判断。已经在用且信任的软件可以保留。</p>"""
        + matrix(both, True)
        + """
<h2 id="verify">下次自己作决定</h2><p>想一想「解决什么问题」「谁提供」「要什么权限」「不合适怎么卸」。从官网直接下载；在设置 → 系统 → 关于查看系统类型。拒绝多余首页、开机启动与推广，一次只试一个改动。</p>
<h2 id="practice">六个练习</h2><p>先说出你的处理办法，再点题目看理由。</p>"""
        + practice(both)
        + """
<small>可离线阅读。点击文内的厂商和帮助链接时才需要联网。<a href="https://motiquies.yuchan.moe/server-help.html?article=windows-cleanup">查看图文教程</a>　<a href="#start">回到开头</a></small></main>
<script>let opened=[];addEventListener('beforeprint',()=>{opened=[...document.querySelectorAll('details:not([open])')];opened.forEach(x=>x.open=true)});addEventListener('afterprint',()=>opened.forEach(x=>x.open=false));</script></html>"""
    )
    dest.write_text(html.replace("直接下载；", "直接下载。"), "utf8")


if __name__ == "__main__":
    handout(Path("deliver/01A-软件替换对照与练习.html"))
