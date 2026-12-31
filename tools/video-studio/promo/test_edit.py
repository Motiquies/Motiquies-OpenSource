"""Exercise the edit, camera and masks from a clean copy. No audio, fonts or videos needed."""

import numpy as np
import v23
import camera
import seaside_v8 as s


def check():
    schedule = sorted(
        v23.times[:-1] + [frame for changes in v23.tail_changes.values() for frame, text in changes]
    )
    assert len(schedule) == len(set(schedule)) == 156 and schedule[0] == 0 and schedule[-1] == 3939
    assert v23.times[-1] == 4152 and min(np.diff(v23.times)) >= 15
    assert v23.wave(-7).crop((0, 0, 1080, 1919)).getbbox() is None
    assert v23.wave(7).getextrema() == (255, 255)
    assert v23.wave(0).getpixel((540, 928)) < 128 < v23.wave(0).getpixel((540, 929))
    assert s.cut == 900 and (s.W, s.H, s.FPS) == (1920, 1080, 60)
    # The analytic edge reaches the bottom pixel's antialiasing footprint before
    # compose() switches from the unmasked shot on the following frame.
    assert s.wave(-7).crop((0, 0, 1920, 1079)).getbbox() is None
    assert s.wave(-7).getextrema() == (0, 78)
    assert s.wave(7).getextrema() == (255, 255)
    table = camera.tracks()
    assert table.shape == (1080, 10)
    assert np.all(np.isfinite(table))
    steps = np.linalg.norm(np.diff(table[:, [1, 3]], axis=0), axis=1) * 60
    np.testing.assert_allclose(steps, camera.WALK, rtol=0, atol=0.0002)
    depth = np.zeros((1080, 1920), dtype=np.float32)
    depth[1078, 1] = 0.5
    z = camera.depth_plane(depth, -1.0, -0.2)
    assert z.shape == (540, 960) and z.dtype == np.dtype("<u2")
    assert z[0, 0] == 20 and z[0, 1] == 10 and z[-1, -1] == 10
    print("V23 (4152 frames, 156 caption cues) and V8 (1080 rail poses) checked")


if __name__ == "__main__":
    check()
