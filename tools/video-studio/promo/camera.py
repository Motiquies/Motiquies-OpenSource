"""The 18 s Seaside V8 camera rail, in blocks. No game, account or world required."""

import argparse
import math
from pathlib import Path

import numpy as np

# Original Catmull–Rom waypoints in the recording area's coordinate system (x,z).
WAYPOINTS = [
    [-235, 10.5],
    [-230, 10.5],
    [-220, 10.5],
    [-214, 10.5],
    [-211, 9.8],
    [-209, 7.7],
    [-208.5, 4.8],
    [-208.5, 1],
    [-208.5, -2.9],
    [-208.51, -5.8],
    [-208.85, -8.35],
    [-210.6, -11.6],
    [-211.4, -14.1],
    [-211.5, -16],
    [-210.9, -19],
    [-209.85, -22.7],
    [-209.52, -26],
    [-209.48, -34],
    [-209.6, -44],
    [-209.5, -53],
    [-209.5, -60],
]
FRAMES = 1080
FPS = 60
WALK = 4.317
EYE = 2.53
LAG = 5.25
FOV = 68


def rail():
    points = np.asarray(WAYPOINTS, dtype=np.float64)
    a, b, c, d = (v[:, None, :] for v in (points[:-3], points[1:-2], points[2:-1], points[3:]))
    t = np.arange(240)[None, :, None] / 240.0
    curve = b + 0.5 * (
        (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t * t * t
    )
    path = curve.reshape((-1, 2))
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    return path, arc


def ease(t):
    v = np.clip(t, 0.0, 1.0)
    return v * v * (3.0 - 2.0 * v)


def walk(t, path, arc):
    x, z = [np.interp(t, arc, col) for col in path.T]
    x = np.where(t < 0, t - 230, x)
    z = np.where(t < 0, 10.5, z)
    y = (
        64
        - ease((8.1 - z) / 1.2)
        - ease((-z - 4) / 0.55) / 16
        + ease((-z - 6.8) / 0.55) / 16
        - ease((-z - 8.5) / 0.65) / 16
        + 17 * ease((-z - 23.6) / 1.40) / 16
        - ease((-z - 27.7) / 0.55) / 16
    )
    return x, y, z


def tracks():
    path, arc = rail()
    frames = np.arange(FRAMES, dtype=float)
    distance = 1.0 + frames * WALK / FPS
    if distance[-1] >= arc[-1]:
        raise ValueError("Camera rail must extend beyond the last frame")
    x, y, z = walk(distance, path, arc)
    cx, _, cz = walk(distance - LAG, path, arc)
    yaw = np.degrees(np.arctan2(cx - x, z - cz))
    pitch = np.zeros_like(yaw)
    focal = np.full_like(yaw, 1 / math.tan(math.radians(FOV) * 0.5))
    return np.column_stack((frames, cx, y + EYE, cz, yaw, pitch, focal, x, y, z))


def depth_plane(buffer, m22, m32):
    """Convert OpenGL bottom-up depth to the 960 x 540 little-endian centimetre plane."""
    src = np.asarray(buffer)
    if src.shape != (1080, 1920):
        raise ValueError("Expected a full resolution GL depth buffer")
    raw = src[-2::-2, 1::2]
    cm = 100 * m32 / (2 * raw - 1 + m22)
    return np.clip(np.floor(cm + 0.5), 0, 65535).astype("<u2")


def verify(folder):
    actual = np.loadtxt(folder / "summer60.csv", delimiter=",")
    expected = tracks()
    if actual.shape != (FRAMES, 9):
        raise ValueError("Unexpected recording dimensions")
    np.testing.assert_allclose(actual[:, :7], expected[:, :7], atol=0.00002, rtol=0)
    if (folder / "summer60.zbuf").stat().st_size != FRAMES * 960 * 540 * 2:
        raise ValueError("Missing depth frames")
    print("All camera positions and rotations match the recording")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path)
    parser.add_argument(
        "--csv", type=Path, help="Artist's rail, distinct from the game capture and depth format"
    )
    opts = parser.parse_args()
    if opts.verify:
        verify(opts.verify)
    if opts.csv:
        with opts.csv.open("x", encoding="ascii", newline="") as stream:
            np.savetxt(
                stream,
                tracks(),
                fmt="%.9f",
                delimiter=",",
                comments="",
                header="frame,camera_x,camera_y,camera_z,yaw,pitch,focal,actor_x,actor_y,actor_z",
            )
    print(FRAMES, FPS, WALK, "blocks per second")
