"""Pixel regression for the independently mounted rubber scroll drum."""

import quiet
import numpy as np
from controls import mouse, surface


def shot(side, t, turn):
    b, s, c = surface(330, 500)
    c.clear(0xFFFFFFFF)
    mouse(
        c,
        165,
        240,
        288,
        side,
        t,
        (1.00, 1.25) if side == "double" else (1.0,),
        turn,
        0,
        label=False,
    )
    return b.copy()


if __name__ == "__main__":
    for side in ("left", "double", "right", "wheel"):
        ref = shot(side, 0.52, 0.0)
        delta = []
        for j in range(128):
            b = shot(side, 0.48 + j * 0.012, j * 0.0091)
            delta.append(
                [
                    np.count_nonzero(b[91:166, 155:175, :3] != ref[91:166, 155:175, :3]),
                    np.count_nonzero(b[88:162, 62:120] != ref[88:162, 62:120]),
                    np.count_nonzero(b[88:162, 210:268] != ref[88:162, 210:268]),
                ]
            )
        active = [bool(q) for q in np.max(delta, axis=0)]
        print(side, active)
        assert active == [side == "wheel", side in ("left", "double"), side == "right"]
