"""Check the episode starts, endings and arrangement inputs missing from test_episodes.
Run from the focus directory. No VM, network, video encoding or music generation.
"""

from pathlib import Path
import json

from arrange import plan
from musiccut import T, songs, where_music
from overture import Overview, SLOTS, white
from render import surface
from shore import Rush
from titles import show, endlinks
from welcome import music, home


def sample_frames():
    image, surf, canvas = surface()
    overview = Overview()
    count = 0
    try:
        for start, stop in zip(SLOTS[1:-1], SLOTS[2:], strict=True):
            canvas.clear(white)
            overview.draw(image, canvas, (start + stop) // 2)
            assert image[:, :, :3].std() > 3, start
            count += 1
    finally:
        overview.close()

    for film in T[1:]:
        for draw, length in ((show, film.intro), (endlinks, film.ends)):
            section = Rush("footage/" + film.scene + ".mp4")
            try:
                for fr in [length // 3, length * 4 // 5]:
                    canvas.clear(white)
                    draw(canvas, film, fr, section)
                    assert image[:, :, :3].std() > 3, (film.key, draw.__name__, fr)
                    count += 1
            finally:
                section.close()
    return count


def check_cuts():
    sources = [music, *(where_music(k) for k in songs), home / "paper.wav", home / "keys.wav"]
    for p in sources:
        assert p.is_file() and p.stat().st_size > 1024, p
    for film in T:
        actual = json.loads(Path(f"proof/verify-{film.key}.json").read_text("utf-8"))["sourceAudio"]
        if film.no == 0:
            assert all(
                k == "welcome-aac" and 0 <= cue and cue + b - a < 158 for k, a, b, cue in actual
            )
            continue
        for (key, start, end, offset, _), (tag, a, b, cue) in zip(
            plan(film.no), actual, strict=True
        ):
            assert key == tag, film.key
            ticks = ((a, start), (b, end), (cue, offset))
            assert all(abs(seconds - value / 60) < 0.0001 for seconds, value in ticks), film.key
    return len(sources)


if __name__ == "__main__":
    print(
        f"{sample_frames()} sampled frames, {check_cuts()} audio inputs, {len(T)} cut lists checked"
    )
