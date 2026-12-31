"""Offline checks for the route edition. No recordings, network, media decoder or display."""

import json
import os
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import quiet
import trail_credits as credits
import trail_mix
import trail_viewer as guide


class Structure(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.external = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id":
                self.ids.append(value)
            if name in ("src", "href") and value and ("://" in value or value.startswith("//")):
                self.external.append(value)


def check():
    rows = guide.dataset()
    assert [x["k"] for x in rows] == guide.ORDER
    assert len(rows) == 24
    assert sum(x["frames"] for x in rows) == 358731
    assert sum(len(x["chapters"]) for x in rows) == 347
    assert sum(len(c["caps"]) for x in rows for c in x["chapters"]) == 766
    assert [r[1] for r in guide.PRIMARY] == [
        ["01", "02", "07", "08", "09"],
        ["06", "07", "08", "09"],
        ["10", "10A", "10B", "10C"],
    ]
    assert "Prism" not in guide.metadata(rows)
    with TemporaryDirectory() as tmp, patch.dict(os.environ, {"MQ_LOGO_MOV": ""}):
        out = Path(tmp)
        guide.build(out, preview=True, exercise=False)
        html = (out / "Start.html").read_text("utf8")
        structure = Structure()
        structure.feed(html)
        assert not structure.external
        assert len(structure.ids) == len(set(structure.ids))
        assert {
            "chapterTab",
            "lessonTab",
            "words",
            "playlist",
            "music",
            "query",
            "back",
            "results",
            "data",
        } <= set(structure.ids)
        assert "__TRAILS__" not in html
        data = json.loads(html.split('id="data">', 1)[1].split("</script>", 1)[0])
        assert not any(r["ready"] for r in data["episodes"])
        assert [x["k"] for x in data["episodes"]] == guide.ORDER
        assert all(not x["tracks"] for x in data["episodes"])
        display = out / "credit.json"
        credit = dict(
            title="曲名",
            artist="演奏者",
            start=0.25,
            show=0.32,
            seconds=4.6,
            safe=[920, 12, 896, 102],
            private_note="only in the edit",
        )
        sheet = {r["k"]: [credit] for r in rows}
        display.write_text(json.dumps(sheet), "utf8")
        guide.build(out, preview=True, exercise=False, credits=display)
        page = (out / "Start.html").read_text("utf8")
        assert "only in the edit" not in page and "曲名" in page
        assert (out / "tracks.txt").read_text("utf-8-sig").count("演奏者") == 24
        edits = {"cuts": {k: [{"start": 0.25}] for k in sheet}}
        credits.check_edit(sheet, edits)
        edits["cuts"]["10B"][0]["start"] += 1 / 60
        try:
            credits.check_edit(sheet, edits)
            raise AssertionError("Mismatched song start passed")
        except ValueError:
            pass
        credits.attach(rows, credits.read_sheet(display))
        assert rows[0]["tracks"] == [{"t": 15, "title": "曲名", "artist": "演奏者"}]
        for bad in [dict(show=3), dict(safe=[1000, 2, 950, 97]), dict(artist=""), dict(start=-1)]:
            display.write_text(json.dumps({"00": [dict(credit, **bad)]}), "utf8")
            try:
                credits.read_sheet(display)
                raise AssertionError("Invalid credits passed the check")
            except ValueError:
                pass
        from types import SimpleNamespace

        label = SimpleNamespace(first=80, until=245)
        assert credits.schedule([0, 60, 180, 300, 420], [label]) == [
            (0, 60, None),
            (60, 300, label),
            (300, 420, None),
        ]
        cue = out / "cue.srt"
        cue.write_text("1\n00:00:00,500 --> 00:00:01,000\n字幕核对\n", "utf8")
        row = {"k": "01", "chapters": [{"caps": [(30, 60, "字幕核对")]}]}
        guide.validate_cues(row, cue)
        row["chapters"][0]["caps"][0] = (31, 60, "字幕核对")
        try:
            guide.validate_cues(row, cue)
            raise AssertionError("A one-frame subtitle drift passed the check")
        except ValueError:
            pass
        sample = out / "sample.txt"
        sample.write_text("test input", "ascii")
        config = out / "test.json"
        record = {"file": sample.name, "sha256": trail_mix.digest(sample)}

        def cut(name):
            return [
                {
                    "id": name,
                    "start": 0,
                    "sourceIn": 0,
                    "duration": 1,
                    "gain": 1,
                    "speed": 1,
                    "fadeIn": 0.01,
                    "fadeOut": 0.01,
                }
            ]

        plan = {"inputs": {"a": record, "b": record}, "cuts": {"01": cut("a")}}
        config.write_text(json.dumps(plan), "utf8")
        assert trail_mix.load_edit(config)["resolved"]["a"] == sample.resolve()
        plan["cuts"]["06"] = cut("b")
        config.write_text(json.dumps(plan), "utf8")
        try:
            trail_mix.load_edit(config)
            raise AssertionError("Reusing a recording under another name passed the check")
        except ValueError as e:
            assert "twice" in str(e)
        del plan["cuts"]["06"]
        config.write_text(json.dumps(plan), "utf8")
        sample.write_text("changed", "ascii")
        try:
            trail_mix.load_edit(config)
            raise AssertionError("Modified input passed the check")
        except ValueError as e:
            assert "changed" in str(e)
    print("24 episodes, three routes, 347 chapters and 766 timed cues OK")


if __name__ == "__main__":
    check()
