"""Optional headless QA of the complete, local audience edition with a Chromium browser."""

import argparse
import os
from pathlib import Path as P

from playwright.sync_api import sync_playwright

import quiet

cli = argparse.ArgumentParser()
cli.add_argument("directory", type=P)
cli.add_argument("--browser", default=os.environ.get("CHROMIUM_PATH"))
cli.add_argument("--widths", nargs="+", type=int, default=[1366, 390, 320, 768, 1024, 1920])
cli.add_argument("--screenshots", type=P)
args = cli.parse_args()
dest = args.directory.resolve()
home = args.screenshots
if home:
    home.mkdir(parents=True, exist_ok=True)
url = (dest / "Start.html").as_uri()


def verify_layout(ctx, width):
    p = ctx.new_page(
        viewport={"width": width, "height": 910 if width > 500 else 844},
        locale="zh-CN",
        reduced_motion="reduce",
        service_workers="block",
    )
    p.set_default_timeout(24000)
    failures = []
    network = []
    p.on("pageerror", lambda e: failures.append(str(e)))
    p.on("console", lambda e: failures.append(e.text[:132]) if e.type == "error" else None)

    def local(route):
        if route.request.url.startswith("file:"):
            return route.continue_()
        network.append(route.request.url[:75])
        route.abort()

    p.route("**/*", local)
    p.goto(url, wait_until="domcontentloaded")
    p.locator("#list .entry").first.wait_for()

    def size():
        report = p.evaluate("""()=>{
            const elements=[...document.querySelectorAll('h1,h2,button,summary,.metas,.panel,.switch,main,aside')];
            const outside=elements.filter(el=>{
                const b=el.getBoundingClientRect();
                return b.width>0&&(b.left<-.5||b.right>innerWidth+.5||el.clientWidth<el.scrollWidth-3);
            });
            return [document.documentElement.scrollWidth, innerWidth,
                    outside.map(el=>el.className+el.innerText.slice(0,17)).slice(0,4)];
        }""")
        assert report[0] == report[1] and not report[2], report

    def ready(k):
        p.wait_for_function("k=>current.k===k&&video.readyState>=1&&pending===null", arg=k)
        p.wait_for_function("()=>video.readyState>=2&&!video.seeking")

    try:
        ready("00")
        size()
        assert p.locator(".roads button").count() == 3
        if p.locator(".mq-wordmark img").count():
            assert p.locator(".mq-wordmark img").evaluate("(e)=>e.complete&&e.naturalWidth>0")
        for num, k, keys in [
            (0, "01", ["01", "02", "07", "08", "09"]),
            (1, "06", ["06", "07", "08", "09"]),
            (2, "10", ["10", "10A", "10B", "10C"]),
        ]:
            p.locator(".roads button").nth(num).click()
            ready(k)
            size()
            assert p.locator("#list [data-key]").evaluate_all("arr=>arr.map(b=>b.dataset.key)") == keys
            if home and width in (1366, 390) and num == 2:
                p.evaluate("window.scrollTo(0,0)")
                p.wait_for_timeout(120)
                p.screenshot(path=home / f"view-{width}.png")
        p.locator("#chapterTab").click()
        p.locator("#list button").nth(3).click()
        ready("10")
        original = p.evaluate("video.currentTime")
        assert original > 0
        p.locator("#query").fill("更新失败")
        p.locator('#hits [data-key="10A"]').click()
        ready("10A")
        assert p.locator("#back").is_visible()
        p.locator("#back").click()
        ready("10")
        assert abs(p.evaluate("video.currentTime") - original) < 0.08
        p.locator("#words summary").click()
        p.locator("#text button").nth(5).click()
        ready("10")
        assert (
            abs(
                p.evaluate(
                    'video.currentTime-Number(document.querySelectorAll("#text button")[5].dataset.frame)/60'
                )
            )
            < 0.06
        )
        p.locator("#speed").select_option("1.5")
        p.locator("#repeat").click()
        p.wait_for_function("()=>!video.paused&&video.playbackRate===1.5&&video.currentTime>0")
        p.evaluate("video.pause()")
        p.locator("#issue").click()
        p.locator('.catalog button[data-key="10B"]').click()
        ready("10B")
        size()
        assert p.evaluate("lane") == 2
        p.locator("#back").click()
        ready("10")
        for term, expected in [
            ("手机黑屏", "12B"),
            ("升级回退", "10A"),
            ("重新尝试自动更新", "10A"),
            ("导入旧资料", "10B"),
            ("文件消失", "11"),
            ("防火墙", "11B"),
            ("进不了服", "12C"),
            ("掉帧", "13A"),
            ("QQ", "07"),
            ("卸载工具", "01A"),
            ("SHA-256", "11A"),
        ]:
            p.locator("#query").fill(term)
            assert p.locator('#hits [data-key="' + expected + '"]').count() == 1, (term, expected)
        p.locator("#clear").click()
        p.locator('.catalog button[data-key="01A"]').click()
        assert p.locator("#limit").is_visible()
        size()
        count = p.evaluate("episodes.filter(e=>e.ready).length")
        assert count == 24
        credits = p.evaluate("episodes.filter(r=>r.tracks?.length).length")
        if credits:
            assert credits == 24
            assert p.locator("#playlist summary").is_visible()
            p.locator("#playlist summary").click()
            size()
            if home and width in (1366, 390):
                p.locator("#playlist").screenshot(path=home / f"tracks-{width}.png")
            songs = p.evaluate("current.tracks")
            assert p.locator("#music button").count() == len(songs)
            assert p.locator("#allTracks").get_attribute("href") == "tracks.txt"
            p.locator("#music button").last.click()
            ready("01A")
            assert abs(p.evaluate("video.currentTime") - songs[-1]["t"] / 60) < 0.061
            assert p.locator('#music [aria-current="true"]').count() == 1
            for word in [songs[-1]["title"], songs[-1]["artist"]]:
                p.locator("#query").fill(word)
                assert p.locator('#hits [data-key="01A"]').count() == 1
            p.locator('#hits [data-key="01A"]').click()
            ready("01A")
            assert abs(p.evaluate("video.currentTime") - songs[-1]["t"] / 60) < 0.061
        else:
            assert not p.locator("#playlist").is_visible()
        if width == 1366:
            for k in p.evaluate("episodes.filter(e=>e.ready).map(r=>r.k)"):
                p.evaluate("k=>visit(k,0,false,true,false)", k)
                ready(k)
                assert p.evaluate("Math.abs(video.duration-current.frames/60)<.08")
                assert p.evaluate("video.videoWidth===1920 && video.videoHeight===1080")
                if credits:
                    p.locator("#playlist summary").click()
                    assert p.locator("#music button").count() == len(p.evaluate("current.tracks"))
                    for i, row in enumerate(p.evaluate("current.tracks")):
                        song = p.locator("#music button").nth(i)
                        rendered = song.inner_text()
                        assert row["title"] in rendered and all(
                            name.strip() in rendered for name in row["artist"].split("/")
                        )
                        song.click()
                        ready(k)
                        assert abs(p.evaluate("video.currentTime") - row["t"] / 60) < 0.061, (k, row["t"])
                    p.locator("#playlist summary").click()
                size()
        p.goto(url + "#10B@36", wait_until="load")
        ready("10B")
        assert abs(p.evaluate("video.currentTime") - 36) < 0.1
        p.locator("#lessonTab").click()
        p.locator('.catalog [data-key="03"]').click()
        ready("03")
        assert p.locator('#list [aria-current="true"]').get_attribute("data-key") == "03"
        p.locator(".roads button").nth(0).click()
        ready("01")
        assert p.locator('#list [data-key="02"]').count() == 1
        for a in ("01A-实拍找按钮.html", "01A-软件替换对照与练习.html"):
            p.goto((dest / a).as_uri(), wait_until="load")
            p.wait_for_timeout(130)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            assert p.evaluate(
                "Array.from(document.images).filter(e=>e.complete&&!e.naturalWidth).length===0"
            )
        assert not network, network
        assert not failures, failures[:3]
        print(
            width,
            count,
            "navigation, chapters, video, music credits, search, return, exercises OK",
            flush=True,
        )
    finally:
        if failures:
            print("errors", failures[:3], flush=True)
        p.close()


with sync_playwright() as engine:
    b = engine.chromium.launch(
        headless=True,
        executable_path=args.browser,
        args=[
            "--disable-background-networking",
            "--no-first-run",
            "--disable-sync",
            "--disable-component-update",
            "--disable-extensions",
        ],
    )
    try:
        for w in args.widths:
            verify_layout(b, w)
    finally:
        b.close()
