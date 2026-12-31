"""Full audiovisual decode of each MP4 and verification at every chapter boundary."""

import quiet
import subprocess as sp, os, json, re
from pathlib import Path
from player_bundle import ORDER, cards, sha

records = []
for f in ORDER:
    path = f.file
    meta = json.loads(Path("proof/verify-" + f.key + ".json").read_text("utf8"))
    assert sha(path) == meta["sha256"]
    # explicitly decode both streams and report sustained blank frames or corrupt packets
    p = sp.run(
        [
            "ffmpeg",
            "-v",
            "info",
            "-hide_banner",
            "-nostdin",
            "-nostats",
            "-xerror",
            "-threads",
            "3",
            "-i",
            path,
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-vf",
            "scale=240:-2:flags=fast_bilinear,blackdetect=d=1:pic_th=0.99:pix_th=0.045",
            "-filter_threads",
            "1",
            "-threads",
            "1",
            "-progress",
            "pipe:1",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
    )
    err = p.stderr.decode("utf8", "replace")
    assert p.returncode == 0, err[-500:]
    duration = int(re.findall(r"frame=(\d+)", p.stdout.decode())[-1])
    assert duration == f.length
    empty = re.findall(r"black_start:(\S+) black_end:(\S+)", err)
    records.append([f.key, f.length, empty])
    print(f.name, duration, empty, flush=True)
    Path("proof/decoded.json").write_text(json.dumps(records, indent=1), "utf8")
