"""Timeline consistency checks for both Spell cuts without the original footage."""

from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_bytes())


def check():
    lock = read("render-inputs.json")
    assert (lock["width"], lock["height"], lock["fps"], lock["frames"]) == (1920, 1080, 60, 14200)
    patch = read("V45-overlay.json")
    assert len(patch) == 8
    union = set()
    for lang, variant in (("ZH", False), ("EN", False), ("EN", True)):
        keys = read(lang + ".json")
        assert len(keys) == len(set(keys)) == 36
        union.update(keys)
        chapter = "V45-EN" if variant else lang
        if variant:
            assert set(patch) <= set(keys)
        duration = 0
        for key in keys:
            source = lock["clips"][key]
            assert key == source["path"]
            assert not Path(key).is_absolute() and ".." not in Path(key).parts
            row = patch.get(key, source) if variant else source
            assert row["frames"] == source["frames"] > 0 and row["bytes"] > 0
            assert re.fullmatch("[0-9a-f]{64}", row["sha256"])
            duration += row["frames"]
        assert duration == 14200
        text = (ROOT / (chapter + ".ffmeta")).read_text("utf8")
        bounds = re.findall(r"(?m)^TIMEBASE=1/60\nSTART=(\d+)\nEND=(\d+)\ntitle=.+$", text)
        assert len(bounds) == 68
        last = 0
        for a, b in bounds:
            assert int(a) == last < int(b)
            last = int(b)
        assert last == duration
    assert set(lock["clips"]) == union
    print("Spell V44 ZH/EN and V45 EN checked (68 chapters, 14200 frames each)")


if __name__ == "__main__":
    check()
