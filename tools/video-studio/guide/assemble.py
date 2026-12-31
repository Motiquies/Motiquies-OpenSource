"""The shared 60 Hz cue timeline. Episode composition lives in routes.py."""

from render import bind_dates
from cut import ROOT, parse


def timeline():
    items, g, d = parse()
    bind_dates(items, g)
    return items, g, d


def glossary():
    rows = []
    for raw in (ROOT / "terms.txt").read_text("utf8").splitlines():
        if not raw.strip() or raw.startswith("#"):
            continue
        name, keys, detail = raw.split("|")
        assert name and detail and keys.split()
        rows.append([name, keys.split(), detail])
    assert len(set(k[0] for k in rows)) == len(rows)
    return rows
