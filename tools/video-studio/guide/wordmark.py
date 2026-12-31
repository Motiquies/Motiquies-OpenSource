"""Link the approved, operator-provided motion wordmark in the offline player.

Artwork remains external to the source tree. No fonts, paths or substitute marks
are drawn in this module. Without licensed art the source preview is text only.
"""
from __future__ import annotations

from functools import lru_cache
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile


MASTER_SHA256 = "1846713ab5b3fcd52742b0ea7e3d10d227b7d1d902b39c1103e9809df84cf6d2"
PLACEHOLDER = "<!--MQ_WORDMARK-->Motiquies<!--/MQ_WORDMARK-->"
FILTER = "crop=1620:360:400:494,scale=540:120:flags=lanczos,format=rgba"


@lru_cache(maxsize=1)
def render(master: Path) -> tuple[bytes, bytes]:
    # Only the team's 2400 x 1350 RGBA master, also listed as promo art/logo.mov.
    if not master.is_file() or master.stat().st_size != 4187422:
        raise ValueError("Expected the original Motiquies logo master")
    raw = master.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MASTER_SHA256:
        raise ValueError("Unrecognized Motiquies wordmark. Check promo-inputs.json")
    with tempfile.TemporaryDirectory(prefix="mqs-wordmark-") as folder:
        source = Path(folder) / "logo.mov"
        source.write_bytes(raw)
        base = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-threads", "1",
                "-filter_threads", "1", "-i", str(source), "-an", "-vf", FILTER,
                "-threads", "1", "-compression_level", "9", "-pred", "mixed"]
        movie = source.with_suffix(".apng")
        still = source.with_suffix(".png")
        subprocess.run([*base, "-plays", "1", "-f", "apng", movie], check=True)
        subprocess.run([*base, "-ss", "2.5", "-frames:v", "1", "-update", "1", still], check=True)
        moving, poster = movie.read_bytes(), still.read_bytes()
    for data in (moving, poster):
        if not data.startswith(b"\x89PNG\r\n\x1a\n") or data[16:26] != bytes.fromhex("0000021c000000780806"):
            raise ValueError("Expected a 540 x 120 RGBA PNG")
    control = moving.find(b"acTL", 33, 256)
    if control < 0 or moving[control + 4:control + 12] != bytes.fromhex("000000b400000001"):
        raise ValueError("Expected 180 frames and one play")
    return moving, poster


def brand(template: str, out: Path) -> str:
    if template.count(PLACEHOLDER) != 1:
        raise ValueError("Missing or repeated wordmark slot")
    source = os.environ.get("MQ_LOGO_MOV")
    if not source:
        return template.replace(PLACEHOLDER, "Motiquies")
    moving, poster = render(Path(source).expanduser().resolve(strict=True))
    directory = out.resolve() / "画面索引"
    if directory.resolve() != directory:
        raise ValueError("Use a local artwork directory without links")
    directory.mkdir(parents=True, exist_ok=True)
    for filename, content in (("Motiquies-motion.png", moving), ("Motiquies.png", poster)):
        path = directory / filename
        if path.is_symlink() or path.resolve() != path:
            raise ValueError("Unexpected artwork link")
        if path.exists():
            if not path.is_file() or path.read_bytes() != content:
                raise ValueError("Different wordmark in output. Use a fresh directory")
        else:
            with path.open("xb") as f:
                f.write(content)
    art = (
        '<picture class="mq-wordmark">'
        '<source type="image/apng" media="(prefers-reduced-motion: no-preference)" '
        'srcset="画面索引/Motiquies-motion.png">'
        '<img width="540" height="120" alt="Motiquies" draggable="false" '
        'src="画面索引/Motiquies.png"></picture>'
    )
    return template.replace(PLACEHOLDER, art)
