"""Verify a muted visual master and sample representative transitions."""

import json, subprocess as sp
import v23 as v

movie = "Never-Say-Goodbye-V23.mp4"


def ff(*args):
    return sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-nostdin",
            "-threads",
            "2",
            "-filter_threads",
            "1",
            *args,
        ]
    )


from verify_video import verify

verify(movie, 1080, 1920, 4152)
# A subpixel arc at the bottom edge is allowed by the three-pixel antialias filter.
assert v.wave(-7).crop((0, 0, 1080, 1919)).getbbox() is None and v.wave(-7).getextrema()[1] < 128
assert v.wave(7).getextrema() == (255, 255)
assert v.wave(0).getpixel((540, 928)) < 128 < v.wave(0).getpixel((540, 929))


def sheet(file, indices, w, h, n):
    vf = (
        "select="
        + "+".join(r"eq(n\," + str(x) + ")" for x in indices)
        + f",scale={w}:{h}:flags=lanczos,tile={n}x{len(indices) // n}"
    )
    ff("-y", "-i", movie, "-vf", vf, "-frames:v", "1", "-q:v", "2", file + ".jpg")


sheet(
    "V23-full",
    [12, 146, 401, 712, 875, 1412, 1851, 2292, 2661, 3234, 3764, 3965, 3990, 4020, 4151],
    225,
    400,
    5,
)
sheet("V23-sweep", [v.times[36] + d for d in range(-5, 5)], 180, 320, 5)
ff("-i", movie, "-f", "null", "-")
print("All frames decoded")
