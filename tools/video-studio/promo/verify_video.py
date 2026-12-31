"""Check frame order and duration in presentation order, including the last frame."""

import json
import subprocess
from fractions import Fraction


def verify(filename, width, height, count):
    data = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-of",
                "json",
                "-show_entries",
                "stream=codec_type,width,height,avg_frame_rate,time_base,nb_frames:packet=pts",
                filename,
            ]
        )
    )
    streams = data["streams"]
    assert len(streams) == 1 and streams[0]["codec_type"] == "video", (
        "Expected a silent visual master"
    )
    s = streams[0]
    assert (s["width"], s["height"], s["avg_frame_rate"], int(s["nb_frames"])) == (
        width,
        height,
        "60/1",
        count,
    )
    points = sorted(p["pts"] for p in data["packets"])
    tb = Fraction(s["time_base"])
    assert len(points) == count and all(t * tb * 60 == i for i, t in enumerate(points)), (
        "Unexpected frame timing"
    )
    print(filename, width, height, count, "frames, 60 fps")
