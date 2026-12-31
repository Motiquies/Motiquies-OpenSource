"""Exercise the offline viewer from file URLs in a throwaway local browser context."""

import sys, re, os, json
from pathlib import Path
from playwright.sync_api import sync_playwright

out = Path("proof/play")
out.mkdir(parents=True, exist_ok=True)
root = (
    Path(sys.argv[1]).resolve()
    if sys.argv[1:] and sys.argv[1] not in ["quick", "all", "short"]
    else Path("deliver").resolve()
)
index = (root / "Start.html").as_uri()
extra = []
tested = []
problems = []
frames = []


def sample(page, file):
    page.wait_for_timeout(150)
    page.screenshot(path=str(out / (file + ".png")))


def check(page, label):
    result = page.evaluate("""()=>{let d=document.documentElement, bad=[];for(let el of document.querySelectorAll('.feature, .toolbar, .info, .name, #routes, main, .library, button, .lead, h1,h2, .headline, #matches, .result,.result strong,.result small')){
 let b=el.getBoundingClientRect();if(b.width>0&&(b.x< -2||b.right>d.clientWidth+2||el.scrollWidth>el.clientWidth+3))bad.push([el.tagName,el.id,el.className,b.x,b.width,el.scrollWidth,el.clientWidth,el.innerText.slice(0,22)])}return {width:d.clientWidth,scroll:d.scrollWidth,bad}}""")
    if result["bad"] or result["width"] < result["scroll"]:
        problems.append((label, result))
    tested.append(label)


def video(page):
    return page.evaluate(
        """()=>{const v=document.querySelector('video');return [v.readyState,v.paused,v.currentTime,v.error&&v.error.code,v.videoWidth,v.duration,document.getElementById('ep').innerText]}"""
    )


def ready(page):
    page.wait_for_function(
        '()=>document.getElementById("film").readyState>0||document.getElementById("film").error',
        timeout=9000,
    )
    assert not video(page)[3], video(page)


def run(pw):
    # Prefer the installed browser with H.264 playback. No pinned headless shell or download.
    browsers = [
        Path(os.environ[k]) / "Microsoft/Edge/Application/msedge.exe"
        for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")
        if k in os.environ
    ]
    chosen = os.environ.get("MQ_QA_BROWSER")
    exe = Path(chosen) if chosen else next((p for p in browsers if p.is_file()), None)
    br = pw.chromium.launch(
        executable_path=str(exe) if exe else None,
        headless=True,
        args=["--disable-background-networking", "--no-first-run", "--disable-component-update"],
    )
    ctx = br.new_context(
        locale="zh-CN", viewport={"width": 1500, "height": 960}, reduced_motion="reduce"
    )
    page = ctx.new_page()
    page.set_default_timeout(6500)
    page.on("pageerror", lambda e: problems.append(("JS", str(e)[:260])))
    page.on("console", lambda e: extra.append(e.text[:190]) if e.type == "error" else None)
    page.on(
        "request",
        lambda r: (
            problems.append(("external network", r.url[:85])) if r.url.startswith("http") else None
        ),
    )
    page.goto(index, wait_until="domcontentloaded")
    page.wait_for_timeout(670)
    print("initial", video(page), len(problems), extra[:2], flush=True)
    print(problems[:2], flush=True)
    for w, h in [
        (1500, 960),
        (1280, 800),
        (1080, 720),
        (860, 1024),
        (768, 1024),
        (412, 915),
        (360, 790),
        (320, 690),
    ]:
        page.set_viewport_size(dict(width=w, height=h))
        if w in [1500, 1280, 412, 320]:
            sample(page, "home-" + str(w))
        check(page, "home-" + str(w))
    if "quick" in sys.argv:
        br.close()
        return
    ready(page)
    page.set_viewport_size({"width": 1440, "height": 900})

    def active(k):
        page.wait_for_function(
            '(v)=>document.getElementById("ep").textContent===v && document.getElementById("film").currentTime>.05 && !document.getElementById("film").paused && !document.getElementById("film").seeking && document.getElementById("film").readyState>=3',
            arg=k,
            timeout=10000,
        )
        ready(page)

    def pause():
        page.locator("#film").evaluate("(v)=>v.pause()")

    def search(query, k):
        print("query", query, flush=True)
        page.locator("#search").fill(query)
        assert page.locator("#matches .result").count() > 0, query
        title = page.locator("#matches .result").first.inner_text()
        assert k in title, (query, title)
        check(page, "search " + query)
        page.locator("#matches .result").first.click()
        active(k)
        pause()
        assert page.locator("#sections").get_attribute("aria-pressed") == "true"

    page.locator("#play").click()
    active("00")
    pause()
    page.locator("#toggle").click()
    active("00")
    page.locator("#film").click()
    assert video(page)[1]
    page.locator("#timeline").press("ArrowRight")
    page.wait_for_function("()=>!film.seeking&&film.currentTime>4")
    page.locator("#mute").click()
    assert page.evaluate("()=>film.muted")
    page.locator("#mute").click()
    assert not page.evaluate("()=>film.muted")
    page.locator("#fullscreen").click()
    page.wait_for_function("()=>!!document.fullscreenElement")
    page.wait_for_timeout(240)
    assert page.evaluate(
        "()=>by('film').getBoundingClientRect().bottom<=document.querySelector('.transport').getBoundingClientRect().top+.01"
    )
    sample(page, "wide-pause")
    page.locator("#fullscreen").click()
    page.wait_for_function("()=>!document.fullscreenElement")
    page.locator("#timeline").focus()
    page.keyboard.press("Home")
    page.wait_for_function("()=>!film.seeking&&film.currentTime<1")
    page.locator("#toggle").click()
    active("00")
    pause()
    page.keyboard.press("Space")
    active("00")
    page.keyboard.press("Space")
    assert video(page)[1]
    check(page, "transport")
    keyset = page.evaluate(
        "()=>JSON.parse(document.querySelector('#catalog').textContent).map(j=>[j.k,j.chapters.length,j.frames])"
    )
    count = 0
    for a, (k, n, d) in enumerate(keyset):
        if "short" in sys.argv:
            break
        page.locator("#episodes").click()
        page.locator('[data-key="' + k + '"]').click()
        active(k)
        v = video(page)
        assert v[4] == 1920 and abs(v[5] - d / 60) < 0.04, (k, v)
        pause()
        picks = page.locator("#quickLesson")
        assert picks.is_visible() == (k in ("10", "01A"))
        if k in ("10", "01A"):
            assert picks.locator("button,a").count() == (4 if k == "01A" else 3)
            if k == "01A":
                with ctx.expect_page() as p:
                    picks.locator("a", has_text="软件替换").click()
                sub = p.value
                sub.wait_for_load_state()
                assert "软件替换对照与练习" in sub.title() and sub.url.startswith("file:///")
                sub.close()
            for button in picks.locator("button").all():
                button.click()
                page.wait_for_function(
                    "()=>{const v=document.getElementById('film');return !v.paused&&!v.seeking&&v.currentTime>2&&v.readyState>=2}"
                )
                pause()
        check(page, "select " + k)
        page.locator("#sections").click()
        assert page.locator("#list button").count() == n
        cues = page.evaluate(
            'k=>JSON.parse(document.getElementById("catalog").textContent).find(row=>row.k===k).chapters.map(x=>x.t/60)',
            k,
        )
        for i in [0, n // 2, n - 1] if "all" not in sys.argv else range(n):
            t = cues[i]
            el = page.locator("#list button").nth(i)
            el.click()
            page.wait_for_function(
                't=>{const v=document.getElementById("film"); return !v.paused&&!v.seeking&&Math.abs(v.currentTime-t)<1.2&&v.readyState>=2}',
                arg=t,
            )
            pause()
            page.wait_for_function(
                "i=>document.querySelector('#list [aria-current=true]')?.dataset.i===String(i)",
                arg=i,
            )
            count += 1
        frames.append([k, n, d, count])
        print("verified", frames[-1], flush=True)
        if k in ["01A", "07", "13"]:
            sample(page, "last-" + k)
        page.locator("#words summary").click()
        page.locator("#script button").nth(2).click()
        active(k)
        pause()
        page.locator("#words summary").click()
        page.set_viewport_size(dict(width=340, height=755))
        check(page, "phone " + k)
        page.set_viewport_size(dict(width=1440, height=900))
    page.locator("#home").click()
    for term, k in [
        ("ZIP 打不开", "12"),
        ("安卓黑屏怎么办", "12"),
        ("拒绝访问", "02B"),
        ("QQ 绑定", "07"),
        ("vcruntime140.dll", "02B"),
        ("火绒", "01A"),
        ("360拦截", "02B"),
        ("闪退日志", "13"),
        ("卡顿", "09"),
        ("预载", "09"),
        ("解压失败", "12"),
        ("如何卸载", "01A"),
        ("更新失败怎么办", "10"),
        ("重装后找回设置", "10"),
        ("还要重启几次", "10"),
        ("手机迁移", "10"),
        ("卸载后怎么选工具", "01A"),
    ]:
        search(term, k)
    page.locator("#search").fill("无意义的输入xyz?#9")
    assert page.locator("#empty").is_visible()
    page.locator("#reset").click()
    page.locator("#search").fill("绑定")
    sample(page, "binding")
    page.keyboard.press("Escape")
    for n, k in enumerate(["00", "01", "03", "06", "10", "01A"]):
        if n > 0:
            page.locator("#routes button").nth(n).click()
        ready(page)
        check(page, "route " + k)
        if n > 0:
            assert video(page)[6] == k
        if k == "03":
            sample(page, "other")
            page.locator("#next").click()
            active("07")
            pause()
    page.locator("#home").click()
    page.locator("#auto").check()
    page.locator("#play").click()
    active("00")
    page.locator("#film").evaluate("(v)=>v.currentTime=v.duration-0.29")
    active("01")
    pause()
    page.locator("#auto").uncheck()
    page.locator("#speed").select_option("0.75")
    assert page.locator("#film").evaluate("v=>v.playbackRate") == 0.75
    page.locator("#film").evaluate("(v)=>v.currentTime=71.22")
    page.wait_for_function('()=>!document.getElementById("film").seeking')
    page.locator("#replay").click()
    active("01")
    pause()
    assert abs(video(page)[2] - 61.22) < 2
    page.reload(wait_until="domcontentloaded")
    ready(page)
    print("restore", page.locator("#restore").inner_text(), flush=True)
    page.locator("#restore").click()
    active("01")
    assert abs(video(page)[2] - 61) < 2, video(page)
    pause()
    page.locator("#repeat").click()
    active("01")
    assert video(page)[2] <= 62
    br.close()


if __name__ == "__main__":
    try:
        with sync_playwright() as p:
            run(p)
    finally:
        audit = {"checks": tested, "problems": problems, "messages": extra, "playback": frames}
        (out / "report.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), "utf8")
        print(
            "RESULT", len(tested), len(frames), len(problems), repr(problems[:1])[:270], extra[:2]
        )
    if problems or extra:
        sys.exit(1)
