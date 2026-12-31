"""Check navigation and stop cards offline, without loading the 414 visual inputs."""

from __future__ import annotations

import ast
import os
import re
from collections import Counter
from pathlib import Path


def main():
    if os.environ.get("MQ_PLAN_ONLY") != "1":
        raise SystemExit("Run via videokit.py check in a new scratch tree.")
    import care
    from cut import stamp
    from player_bundle import OUT, dataset, fmt, player, titles
    from practice import HANDOUT, INDEX, plan

    films = dataset()
    items = {f["k"]: f for f in films}
    notices = Counter()
    all_pages = {}
    for f in films:
        pages = f["chapters"]
        all_pages[f["k"]] = Counter(page["title"] for page in pages)
        labels = Counter()
        for page in pages:
            assert fmt(page["t"]) == stamp(page["t"])[3:]
            assert len(page["notices"]) == len(page["caps"])
            assert not page.get("tips") or len(page["tips"]) == len(page["caps"])
            for (a, b, text), flag in zip(page["caps"], page["notices"]):
                assert page["t"] <= a < b <= page["e"] <= f["frames"]
                mark = care.marked(text)
                assert flag == (mark.kind if mark else "")
                if flag:
                    labels[mark] += 1
                    notices[flag] += 1
        assert labels and labels == Counter(care.directory()[0][f["k"]].values())
    text_only = dataset(silent=True)
    assert all(f["file"].endswith(".silent.mp4") for f in text_only)
    assert plan(text_only)["video"].endswith(".silent.mp4")
    data = plan(films)
    assert len(data["lessons"]) == 8 and len(set(a["frame"] for a in data["lessons"])) == 8
    assert data["video"] == items["01A"]["file"]
    page = Path("offline.html").read_text("utf8")
    lines = ast.literal_eval(re.search(r"const synonyms\s*=\s*(\[.*?\]);", page, re.S)[1])
    targets = re.findall(r'data-film="([^"]+)" data-find="([^"]+)"', page)
    assert len(targets) == 8
    for key, *links in lines:
        assert key and len(links) >= 2 and len(links) % 2 == 0
        targets.extend(zip(links[::2], links[1::2]))
    for key, chapter in targets:
        assert all_pages[key][chapter] == 1, (key, chapter)
    player(films)
    titles()
    start = (OUT / "Start.html").read_text("utf8")
    training = (OUT / INDEX).read_text("utf8")
    sheet = (OUT / HANDOUT).read_text("utf8")
    assert HANDOUT in start and INDEX in start and HANDOUT in training and INDEX in sheet
    assert "__MQ_DATA__" not in start and "__LESSONS__" not in training
    assert not list(OUT.rglob("*.png"))
    print(
        f"Offline navigator checks: {len(targets)} links, {len(data['lessons'])} exercises, {dict(notices)}"
    )


if __name__ == "__main__":
    main()
