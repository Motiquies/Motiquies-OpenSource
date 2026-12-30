"""Optional regression tests. Use a local Chromium executable. Synthetic inputs only."""

import csv
import io
import math
import statistics as st
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

P = Path
root = P(__file__).resolve().parent
if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit(
            "python qa_report.py <existing local Chromium executable> <new external report directory>"
        )
    exe = P(sys.argv[1]).resolve(strict=True)
    out = P(sys.argv[2]).resolve()
    if not exe.is_file() or out.is_relative_to(root.parents[2]) or out.exists():
        raise SystemExit("Supply an installed browser and an unused path outside the repository")
    out.mkdir()
url = (root / "movement.html").as_uri()
columns = "frame_ns,tick_ns,world_ns,block_draw_ns,hud_ns,poll_ns,swap_ns,block_tick_ns,entities_ns,player_ns,particles_ns,textures_ns,input_ns,epoch_ms,end_us,moving,turning,slot_change,swinging,entities_loaded,heap_used_mib,render_thread_cpu_ns,gpu_render_span_ns,frame_index,slowest_1pct"


def samples(multiplier=1, cpu=True, n=4221):
    elapsed = 0
    values = [columns]
    for i in range(n):
        state = 4 * i // n
        t = int(([9, 11, 18, 25][state] + (60 if i % 211 == 0 else i % 5)) * 1e6 * multiplier)
        elapsed += t // 1000
        parts = [
            t,
            t // 4,
            t // 2,
            t // 5,
            t // 10,
            0,
            0,
            t // 6,
            0,
            0,
            0,
            0,
            0,
            1751321375000 + i,
            elapsed,
            state // 2,
            state % 2,
            int(i % 250 == 0),
            0,
            93,
            2638,
            int(t * 0.7) if cpu else -1,
            t // 3 if cpu else -1,
            i,
            int(i % 211 == 0),
        ]
        values.append(",".join(map(str, parts)))
    return ("\ufeff" + "\r\n".join(values)).encode("utf8")


def test_frame_times(raw):
    first = raw.decode("utf-8-sig")
    rows = [list(map(int, r)) for r in list(csv.reader(io.StringIO(first)))[1:]]
    expected = []
    for i in range(5):
        d = sorted([r[0] for r in rows if i == 4 or r[15] * 2 + r[16] == i], reverse=True)
        expected.append(
            (
                len(d),
                1e9 / st.mean(d),
                1e9 / st.mean(d[: math.ceil(0.01 * len(d))]),
                d[len(d) // 100] / 1e6,
                sum(v > 33333333 for v in d),
            )
            if d
            else None
        )
    return expected


def choose(page, ix, raw, nm="bench-1751321375000.csv"):
    page.locator("#open" + str(ix)).set_input_files(
        {"name": nm, "mimeType": "text/csv", "buffer": raw}
    )
    page.wait_for_function(
        "i=>!document.getElementById('msg'+i).innerText.includes('正在核对')", arg=ix
    )


def verify(page, ix, expected):
    res = page.evaluate("""i=>sets[i].summary.map(s=>s&&[s.n,s.fps,s.low,s.p99,s.over])""", ix)
    for i, d in enumerate(expected):
        if not d:
            assert res[i] is None
        else:
            for j, v in enumerate(d):
                assert abs(res[i][j] - v) < 1e-6, (i, j, v, res[i][j])


def layout(page, name):
    page.wait_for_timeout(160)
    result = page.evaluate(
        """()=>[innerWidth,document.documentElement.scrollWidth,[...document.querySelectorAll('section,main,body,.stat,canvas')].filter(e=>e.getBoundingClientRect().width>0 && (e.getBoundingClientRect().left<-1 || e.getBoundingClientRect().right>innerWidth+1)).map(e=>e.tagName+e.id)]"""
    )
    assert result[1] <= result[0] + 1 and not result[2], (name, result)
    page.screenshot(path=str(out / (name + ".png")), full_page=True)


def conditions(page):
    raw = samples()
    stamp = "1751321375000"
    stem = "bench-" + stamp
    durations = [int(line["frame_ns"]) for line in csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))]
    n = len(durations)
    seconds = sum(durations) / 1e9
    over = sum(t > 33333333 for t in durations)
    # Raw header and driver text must not enter HTML or the copyable summary.
    secret = "not-a-real-user-90"
    header = "\r\n".join(
        [
            "FPS 54.57",
            "2560x1600 render=8 sim=6 vsync=false fpsLimit=120 heapMiB=6400",
            "dh_shader=true transforms=false placement=false textures=false ambient=false map=false radar=false map_progress=false combat=true roster=false dh_render=off",
            f"java=21.0.10+7-LTS arch=amd64 cores=9 player={secret} shaders=false",
            f'gpu=<input value="{secret}">',
            f"start_epoch_ms={stamp} spark_local_requested=false",
            f"frames={n} seconds={seconds} slow_count={(n + 99) // 100} over_33ms={over}",
            "source=" + secret,
        ]
    ).encode("utf-8-sig")

    def obj(value=header, name=stem + ".txt"):
        return {"name": name, "mimeType": "text/plain", "buffer": value}

    source = {"name": stem + ".csv", "mimeType": "text/csv", "buffer": raw}

    def select(ix, files, first="open"):
        page.locator(f"#{first}{ix}").set_input_files(files)
        page.wait_for_function(
            "i=>!document.getElementById('msg'+i).innerText.includes('正在核对')", arg=ix
        )

    select(0, [source, obj()])
    assert page.evaluate("sets[0].env.slice(0,9)") == [
        "关",
        "关",
        "2560 × 1600",
        "8 区块",
        "6 区块",
        "关",
        "120 FPS",
        "6400 MiB",
        "关",
    ]
    verify(page, 0, test_frame_times(raw))
    select(1, [source])
    assert (
        page.locator("#later1").is_visible() and "尚未核对" in page.locator("#envNote").inner_text()
    )
    select(1, obj(header.replace(b"shaders=false", b"shaders=true")), "side")
    assert "光影 关 → 开" in page.locator("#envNote").inner_text()
    assert "远景绘制 关 → 开" not in page.locator("#envNote").inner_text()
    assert page.locator("#later1").is_hidden()
    page.locator("#env0 summary").click()
    page.locator("#env1 summary").click()
    for width in [320, 390, 768, 1536]:
        page.set_viewport_size(dict(width=width, height=906))
        layout(page, "settings-" + str(width))
    with page.expect_download() as download:
        page.locator("#export").click()
    export = out / "with-settings.txt"
    download.value.save_as(export)
    text = export.read_text("utf-8-sig")
    assert "光影 关 → 开" in text and "录制设置" in text
    assert all(part not in text for part in [secret, stamp, "gpu=", "player=", "<input", "bench-"])
    assert secret not in page.locator("body").inner_text()
    select(1, [obj(), source])
    assert "已读取的设置一致" in page.locator("#envNote").inner_text()
    assert "逐帧时间完全相同" in page.locator("#envNote").inner_text()
    select(1, [obj(header.replace(b"shaders=false", b"shaders=unknown")), source])
    assert (
        "光影" in page.locator("#envNote").inner_text()
        and "无法核对" in page.locator("#envNote").inner_text()
    )
    assert page.evaluate("sets[1].env[0]") == "未记录"
    select(
        1,
        [
            source,
            obj(header.replace(b"shaders=false", b"shaders=true").replace(b"sim=6", b"sim=12")),
        ],
    )
    assert "多项设置" in page.locator("#envNote").inner_text()
    for invalid in [
        obj(name="another.txt"),
        obj(b""),
        obj(header.replace(b"frames=4221", b"frames=4220")),
        obj(header.replace(stamp.encode(), b"1751321370000")),
        obj(header.replace(b"seconds=", b"seconds=8")),
        obj(header.replace(b"slow_count=43", b"slow_count=21")),
        obj(header.replace(b"vsync=false", b"vsync=<tag>")),
        obj(b"!" * (1024**2 + 1)),
    ]:
        select(1, [source, invalid])
        assert "TXT 未载入" in page.locator("#msg1").inner_text()
        assert page.locator("#env1").is_hidden() and page.locator("#later1").is_visible()
        verify(page, 1, test_frame_times(raw))
    select(1, obj(), "side")
    assert page.locator("#env1").is_visible()
    select(0, [source])
    assert page.locator("#env0").is_hidden()
    assert "尚未核对" in page.locator("#envNote").inner_text()
    page.locator("#clear0").click()
    page.locator("#clear1").click()
    assert page.locator("#results").is_hidden() and page.locator("#envNote").is_hidden()
    assert page.locator("#env1").text_content() == ""
    print(
        "PASS optional settings, separate selection, mismatch, privacy, 4 extra widths and reset.",
        flush=True,
    )


def suite():
    remote = []
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            executable_path=str(exe),
            args=["--disable-background-networking", "--disable-component-update"],
        )
        context = browser.new_context(locale="zh-CN", accept_downloads=True, offline=True)
        page = context.new_page()
        page.set_default_timeout(8000)
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on(
            "request",
            lambda req: (
                remote.append(req.url.split(":")[0])
                if not req.url.startswith(("file:", "blob:", "data:"))
                else None
            ),
        )
        page.goto(url)
        assert page.locator("#results").is_hidden()
        for width in [1350, 390, 320]:
            page.set_viewport_size({"width": width, "height": 800})
            layout(page, "empty-" + str(width))
        a, b = samples(), samples(0.75, False)
        choose(page, 0, a)
        verify(page, 0, test_frame_times(a))
        assert page.locator("#metrics tbody tr").count() == 5
        choose(page, 1, b)
        verify(page, 1, test_frame_times(b))
        assert page.locator("#metrics tbody tr").count() == 10
        assert "采样不足" in page.locator("#signal").inner_text()
        for width in [1420, 1050, 768, 390, 320]:
            page.set_viewport_size({"width": width, "height": 820})
            layout(page, "comparison-" + str(width))
            page.locator("#pickRun button").first.click()
            assert page.evaluate("chosen") == 0
            for i in range(5):
                page.locator("#groups button").nth(i).click()
                assert page.evaluate("category") == [4, 0, 1, 2, 3][i]
            page.locator("#chart").click(position={"x": 100, "y": 80})
            page.locator("#focus").focus()
            page.keyboard.press("Home")
            assert page.evaluate("cursor") == 0
            page.keyboard.press("End")
            assert page.evaluate("cursor") == 4220
            page.locator("#worst").click()
            assert page.evaluate("cursor===sets[chosen].summary[4].slow[0][23]")
            page.locator("#pickRun button").last.click()
        with page.expect_download() as download:
            page.locator("#export").click()
        export = out / "example.txt"
        download.value.save_as(export)
        body = export.read_text("utf-8-sig")
        assert (
            "记录 A" in body
            and "记录 B" in body
            and "1751321375000" not in body
            and ".csv" not in body
        )
        page.locator("#clear0").click()
        assert not page.locator("#results").is_hidden()
        for text, nm in [
            (b"xx", "foo.zip"),
            (b"", "foo.csv"),
            (a.replace(b"frame_ns", b"totals"), "a.csv"),
            (a.replace(b",1751321375000,", b",<script>,", 1), "b.csv"),
            (a[:550], "b.csv"),
        ]:
            choose(page, 0, text, nm)
            assert "未载入" in page.locator("#msg0").inner_text()
            assert page.evaluate("sets[0]===null && !!sets[1]")
        page.locator("#clear1").click()
        assert page.locator("#results").is_hidden()
        for n in [1, 99, 100, 101, 32768]:
            a = samples(1, True, n)
            choose(page, 0, a)
            verify(page, 0, test_frame_times(a))
        c = list(csv.reader(io.StringIO(samples().decode())))
        for row in c[1:]:
            row[21] = "15625000"
            if int(row[23]) % 211 == 0:
                row[5] = "22000000"
        slow = "\n".join(",".join(v) for v in c).encode()
        choose(page, 0, slow)
        assert "CPU 计时精度较低" in page.locator("#signal").inner_text()
        assert "窗口事件 21 帧" in page.locator("#clues").inner_text()
        assert "CPU 仅看均值" in page.locator("#detail").inner_text()
        assert "系统服务" in page.locator("#clues").inner_text()
        page.locator("#clear0").click()
        print(
            "PASS synthetic checks for 1, 99, 100, 101, 4221 and 32768 frames. 8 layouts. A/B graphs, privacy, invalid formats, reset, export.",
            flush=True,
        )
        conditions(page)
        assert not remote and not errors, (remote, errors)
        context.close()
        browser.close()
        print("No network and no JS errors", flush=True)


if __name__ == "__main__":
    suite()
