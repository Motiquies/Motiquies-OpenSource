"""Fail early on an unresolved shot, including all non-legacy routes."""

import quiet
from routes import *
from render import surface
from director import Play
import sys
from pathlib import Path
from labfilm import notes


def main(tests):
    b, s, c = surface()
    seen = set()
    bad = []
    frames = 0
    for num in tests:
        f = T[num]
        before = None
        for ch, ix in f.path:
            i = scaled(G[ch][ix], num)
            if (ch, ix) in seen:
                continue
            pl = None
            try:
                pl = Play(i, ITEMS, G)
                if before:
                    pl.prev = before
                if (ch, ix) in notes:
                    assert len(notes[ch, ix]) == len(i.durs)
                    for slot, n in enumerate(notes[ch, ix]):
                        v = n[0]
                        assert Path(v.name).is_file()
                        if v.name.endswith(".mp4"):
                            rush = pl.vid(v.name)
                            assert v.end * rush.fps <= rush.n + 0.7, (
                                v.name,
                                v.end,
                                rush.n / rush.fps,
                            )
                for j, stop in enumerate(i.local[1:]):
                    pl.draw(b, c, stop - 31)
                    frames += 1
                seen.add((ch, ix))
                before = i
            except Exception as ex:
                bad.append(
                    [num, ch, ix, j if "j" in locals() else -1, type(ex).__name__, str(ex)[:120]]
                )
            finally:
                if pl:
                    pl.close()
    print("Frames", frames, "shots", len(seen), "missing", len(bad), flush=True)
    for item in bad:
        print(*item)
    if bad:
        sys.exit(5)


if __name__ == "__main__":
    main(list(map(int, sys.argv[1:])) or range(1, len(T)))
