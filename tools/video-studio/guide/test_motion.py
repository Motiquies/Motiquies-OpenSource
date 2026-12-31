"""Deterministic motion and legibility checks for the optional local media kit.

Run without arguments to exercise the easing library in a clean checkout.
Use --screens with the privately staged guide captures and fonts.
"""

from __future__ import annotations

import sys

from choreography import action, arrive, glide, leave, local, settle


def curves():
    for fn in (
        settle,
        glide,
        arrive,
        leave,
        lambda x: action(x, 0, 1),
        lambda x: action(1 - x, 1, 0),
    ):
        assert fn(-0.1) == 0 and fn(1.1) == 1
        values = [fn(i / 240) for i in range(241)]
        assert all(-1e-13 <= b - a <= 0.061 for a, b in zip(values, values[1:]))
        assert fn(0.00001) < 1e-10 and 1 - fn(0.99999) < 1e-10
        assert max(abs(v - i / 240) for i, v in enumerate(values)) > 0.08
    assert local(0.25, [0, 15, 33]) == 0
    assert local(14 / 60, [0, 15, 33]) == 14 / 60
    assert local(32 / 60, [0, 15, 33]) == 17 / 60
    assert action(0, -1, 0) == action(0, 1, 0) == 1
    assert action(1, 1, 1) == 1


def natural_cuts():
    import numpy as np
    from render import expose, surface
    from pen import W

    # A blend of either page would create third-colour text fragments.
    b, canvas, c = surface()
    old = np.full_like(b, 255)
    for direction in ("join", "open"):
        for duration in (2, 9, 30):
            last = -1
            for f in range(duration):
                b.fill(0)
                expose(c, b, direction, old, None, f, duration, 0)
                lane = b[b.shape[0] // 2, :, 0]
                # Only the anti-aliased 3px divider and its edge may blend.
                boundary = round(W * glide((f + 1) / duration))
                assert np.all(lane[: max(boundary - 3, 0)] == 0)
                assert np.all(lane[min(W, boundary + 3) :] == 255)
                if duration < 12:
                    assert not np.any((lane != 0) & (lane != 255))
                edge = int(np.count_nonzero(lane == 0))
                assert last <= edge <= W
                last = edge
            assert last == W


def chat_lens():
    from conversations import input_top, lens_strips, qq_row, room_slide
    from pen import gate, out
    from routes import G

    count = 0
    for chapter in (5, 6, 7):
        disc = chapter != 5
        expired = chapter == 7
        start, sent = (15.45, 23.96) if disc else (15.12, 24.55)
        for frame in range(G[8][chapter].frames):
            t = frame / 60
            pieces, label, tip = lens_strips(t, disc, expired)
            assert label and tip and 1 <= len(pieces) <= 2
            cursor = 0
            for x, y, w, h, left, right in pieces:
                assert left == cursor and left < right <= 1
                assert 0 <= x < x + w <= 414 and 0 <= y < y + h <= 900
                cursor = right
            assert cursor == 1
            count += 1
            if expired:
                assert y <= 340 and 442 <= y + h
                continue
            slide = room_slide(t, disc)
            if 0 < slide < 1:
                assert len(pieces) == 2 and pieces[-1][4] == 1 - slide
                assert y <= 51 and y + h >= 120
            if slide == 0 and not disc:
                assert y <= qq_row(t) - 33 and qq_row(t) + 33 <= y + h
            if slide == 1 and t < start - 1:
                assert y <= 51 and y + h >= 120
            if start - 0.38 <= t <= sent:
                top = input_top(t, disc, start, sent)
                menu = 2.08 < t - start < 3.75
                assert len(pieces) == 1
                assert y <= top - (65 if menu else 0)
                assert top + (56 if disc else 42) <= y + h
            if sent + 0.32 <= t < sent + 1.77:
                anchor = 294 - 56 * gate(t - sent, 1.44, 1.86)
                anchor += 18 * (1 - out((t - sent) / 0.47))
                assert y <= anchor - 23 and y + h >= anchor + 55
            if t >= sent + 2.18:
                assert y <= 340 and 433 <= y + h
    print("Mobile chat frames", count)


def framing():
    from cinema import S, inside, static_params, place
    from director import Play
    from routes import G, ITEMS, scaled

    total = 0
    for chapter in (12, 13):
        page = scaled(G[10][chapter], 9)
        shot = Play(page, ITEMS, G)
        try:
            seen = set()
            for f in range(page.frames):
                k, (s, x, y), _, _, op, _ = static_params(shot, f)
                assert s > 0 and (S[1] - y) / s >= 92, (chapter, f, "top")
                assert (S[1] + S[3] - y) / s <= 835, (chapter, f, "bottom")
                rect = place((s, x, y), shot.f.focus[k])
                assert inside(rect, S), (chapter, f, k, rect)
                if op > 0.99:
                    seen.add(k)
                total += 1
            assert len(seen) == len(shot.f.focus)
        finally:
            shot.close()
    print("Android screen frames", total)


def safety():
    import care
    from collections import Counter
    from package_film import T, cards
    from caption import band
    from player_bundle import dataset

    entries = {d["k"]: d for d in dataset()}
    count = 0
    for film in T:
        labels = Counter()
        for begin, end, s in cards(film)[1]:
            notice = care.marked(s)
            if notice is not None:
                assert end > begin
                labels[notice] += 1
                assert band(s).width() == 1920
        assert labels == Counter(care.directory()[0][film.key].values())
        levels = Counter(v for row in entries[film.key]["chapters"] for v in row["notices"] if v)
        assert levels == Counter(k.kind for k in labels.elements())
        count += sum(levels.values())
    print("Caption safety markers", count)


if __name__ == "__main__":
    curves()
    if "--screens" in sys.argv:
        import quiet

        natural_cuts()
        framing()
        chat_lens()
        safety()
    print("Motion checks passed")
