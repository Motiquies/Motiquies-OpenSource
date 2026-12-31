"""Exercise the generated local practice worksheet. No online resources loaded."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import json
import os
import sys

from practice import HANDOUT, INDEX


def run(base, out, engine):
    edge = os.environ.get("MQ_QA_BROWSER")
    if not edge:
        for key in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
            if key in os.environ:
                candidate = Path(os.environ[key]) / "Microsoft/Edge/Application/msedge.exe"
                if candidate.is_file():
                    edge = str(candidate)
                    break
    browser = engine.chromium.launch(
        headless=True,
        executable_path=edge or None,
        args=[
            "--disable-default-apps",
            "--disable-background-networking",
            "--disable-sync",
            "--mute-audio",
        ],
    )
    ctx = browser.new_context(offline=True, reduced_motion="reduce", locale="zh-CN")
    page = ctx.new_page()
    page.set_default_timeout(20000)
    errors = []
    page.on("pageerror", lambda ex: errors.append(str(ex)[:120]))
    page.on(
        "request",
        lambda r: errors.append(r.url[:120]) if r.url.startswith(("http:", "https:")) else None,
    )
    rows = []
    tested = 0
    page.goto((base / INDEX).as_uri())
    page.wait_for_function("() => document.getElementById('shot').naturalWidth > 0")
    lessons = page.evaluate("group")

    def open_item(i):
        page.locator("#steps button").nth(i).click()
        page.wait_for_function(
            """i=>selected===i && $('shot').src.endsWith('01A-'+group[i].pic+'.png') &&
            $('shot').naturalWidth===group[i].w && $('shot').naturalHeight===group[i].h""",
            arg=i,
        )

    def hit(e, box):
        x, y, w, h = box
        locator = page.locator(e)
        locator.evaluate(
            """(el,box)=>{
           const [x,y,w,h]=box,r=el.getBoundingClientRect();
           const viewer=document.getElementById('zoomBox');
           if(el.id==='large'){
             viewer.scrollLeft=(x+w/2)*r.width/group[selected].w-viewer.clientWidth/2;
             viewer.scrollTop=(y+h/2)*r.height/group[selected].h-viewer.clientHeight/2;
           } else el.scrollIntoView({block:'center'});
        }""",
            box,
        )
        rect = locator.bounding_box()
        page.mouse.click(
            rect["x"] + (x + w / 2) * rect["width"] / lessons[i]["w"],
            rect["y"] + (y + h / 2) * rect["height"] / lessons[i]["h"],
        )

    for width in [320, 360, 390, 580, 760, 801, 900, 1024, 1190, 1440, 1920, 2560]:
        page.set_viewport_size({"width": width, "height": 800 if width < 1024 else 925})
        for i, item in enumerate(lessons):
            open_item(i)
            if (width, i) in [(1440, 5), (390, 6), (1440, 2), (320, 0), (900, 1)]:
                page.screenshot(path=str(out / f"layout-{width}-{i}.png"), full_page=True)
            bad = page.evaluate("""()=>{
             const bound=document.documentElement.clientWidth;
             return [...document.querySelectorAll('body,header,main,.grid,.left,.tray,.paper,button,#feedback,p,.panel,h1,h2,.stepbar,a')].filter(el=>{
               const r=el.getBoundingClientRect();
               return r.width&&(r.x< -1||r.right>bound+1||el.scrollWidth>el.clientWidth+3)
             }).map(el=>[el.tagName,el.id,el.outerHTML.slice(0,47),el.scrollWidth,el.clientWidth])
            }""")
            assert not bad, (width, i, bad)
            rows.append([width, i])
            if width not in (1440, 390):
                continue
            for j, opt in enumerate(item["answers"]):
                for box in opt["boxes"]:
                    hit("#small", box)
                    assert (
                        page.locator("#choices button").nth(j).get_attribute("aria-pressed")
                        == "true"
                    ), (width, i, j)
                    assert page.locator("#small .box").count() == len(opt["boxes"])
                    assert (
                        page.locator("#feedback").evaluate("(el)=>el.classList.contains('good')")
                        == opt["correct"]
                    )
                    tested += 1
            key = next(n for n, opt in enumerate(item["answers"]) if opt["correct"])
            page.locator("#zoom").click()
            assert page.locator("#viewer").is_visible()
            hit("#large", item["answers"][key]["boxes"][0])
            assert not page.locator("#viewer").is_visible()
            assert page.locator("#feedback.good").is_visible(), (width, i)
            tested += 1
        if width in (390, 1440):
            page.locator("#next").click()
            assert page.locator("#done").is_visible()
            page.locator("#redo").click()
            assert page.evaluate("completed.size") == 0
    for i, item in enumerate(lessons):
        open_item(i)
        page.locator("#review").click()
        start = item["frame"] / 60
        page.wait_for_function(
            "t=>!v.paused&&!v.seeking&&v.readyState>=2&&v.currentTime>=t-.12&&v.currentTime<t+1.8",
            arg=start,
        )
        page.evaluate("t=>{v.currentTime=t-.18}", item["end"] / 60)
        page.wait_for_function(
            "t=>v.paused && !v.seeking && Math.abs(v.currentTime-t)<.34", arg=item["end"] / 60
        )
        page.keyboard.press("Escape")
        assert not page.locator("#viewer").is_visible()
    page.locator("header a").last.click()
    page.wait_for_url((base / HANDOUT).as_uri())
    assert page.locator(".tool-card").count() == 8
    assert page.locator(".practice-set details").count() == 6
    page.locator('a[href*="实拍找按钮"]').click()
    page.wait_for_url((base / INDEX).as_uri())
    assert not errors, errors
    browser.close()
    return {"views": len(rows), "hit_tests": tested, "clips": len(lessons), "errors": errors}


if __name__ == "__main__":
    base = Path(sys.argv[1] if len(sys.argv) > 1 else "deliver").resolve()
    proof = Path("proof/practice")
    proof.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        data = run(base, proof, p)
    (proof / "results.json").write_text(json.dumps(data, indent=2), "utf8")
    print(data)
