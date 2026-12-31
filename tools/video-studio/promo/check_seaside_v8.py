"""Verify continuous motion, constant frame times and a muted video stream."""

import subprocess as sp
from verify_video import verify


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


def frames(p):
    rows = ff("-i", p, "-an", "-vf", "scale=160:90", "-f", "framemd5", "-").decode().splitlines()
    return [x.split(",")[-1] for x in rows if not x.startswith("#")]


movie = "Motiquies-Seaside-V8.mp4"
verify(movie, 1920, 1080, 1080)
f = frames(movie)
assert len(set(f)) == len(f) == 1080

print("1080 distinct frames, constant timestamps, silent video")


def sheet(name, indices, w, h):
    vf = (
        "select="
        + "+".join(r"eq(n\," + str(x) + ")" for x in indices)
        + f",scale={w}:{h}:flags=lanczos,tile=3x{len(indices) // 3}"
    )
    ff("-y", "-i", movie, "-vf", vf, "-frames:v", "1", "-q:v", "2", name + ".jpg")


sheet("V8-full", [45, 126, 198, 258, 389, 484, 543, 601, 691, 793, 883, 1079], 420, 236)
sheet("Seaside-V8", [476, 550, 602, 682, 793, 1050], 384, 216)
sheet(
    "V8-inspect",
    [73, 174, 195, 218, 275, 422, 448, 505, 581, 615, 660, 757, 772, 799, 815],
    360,
    202,
)
